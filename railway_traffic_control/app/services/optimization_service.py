from typing import List, Dict, Tuple, Optional
import numpy as np
from datetime import datetime, timedelta
from ortools.sat.python import cp_model
from app.models.train import Train, TrainPriority
from app.models.section import Section
from app.models.schedule import Schedule
from app.utils.database import db

class OptimizationService:
    def __init__(self):
        self.model = None
        self.solver = None
        
    def optimize_section_scheduling(self, section_id: int, time_window: int = 3600) -> Dict:
        """
        Optimize train scheduling for a specific section using constraint programming
        """
        section = Section.query.get(section_id)
        if not section:
            return {"error": "Section not found"}
        
        # Get pending schedules for this section
        current_time = datetime.now()
        end_time = current_time + timedelta(seconds=time_window)
        
        schedules = Schedule.query.filter(
            Schedule.section_id == section_id,
            Schedule.scheduled_arrival >= current_time,
            Schedule.scheduled_arrival <= end_time,
            Schedule.status.in_(['PENDING', 'CONFIRMED'])
        ).all()
        
        if not schedules:
            return {"message": "No schedules to optimize", "optimized_schedules": []}
        
        return self._solve_constraint_optimization(section, schedules)
    
    def _solve_constraint_optimization(self, section: Section, schedules: List[Schedule]) -> Dict:
        """
        Solve scheduling optimization using CP-SAT solver
        """
        model = cp_model.CpModel()
        
        # Variables
        num_trains = len(schedules)
        max_time = 24 * 60  # 24 hours in minutes
        
        # Decision variables: start time for each train
        start_times = {}
        end_times = {}
        
        for i, schedule in enumerate(schedules):
            train = schedule.train
            travel_time = section.get_travel_time(train.max_speed)
            
            # Convert scheduled time to minutes from midnight
            scheduled_minutes = schedule.scheduled_arrival.hour * 60 + schedule.scheduled_arrival.minute
            
            # Allow some flexibility around scheduled time
            earliest_start = max(0, scheduled_minutes - 30)  # 30 min buffer
            latest_start = min(max_time - travel_time, scheduled_minutes + 30)
            
            start_times[i] = model.NewIntVar(earliest_start, latest_start, f'start_{i}')
            end_times[i] = model.NewIntVar(earliest_start + travel_time, latest_start + travel_time, f'end_{i}')
            
            # Constraint: end_time = start_time + travel_time
            model.Add(end_times[i] == start_times[i] + int(travel_time))
        
        # No overlap constraints
        for i in range(num_trains):
            for j in range(i + 1, num_trains):
                # Either train i finishes before train j starts, or vice versa
                model.AddBoolOr([
                    end_times[i] <= start_times[j],
                    end_times[j] <= start_times[i]
                ])
        
        # Minimum headway constraints
        min_headway = section.min_headway
        for i in range(num_trains):
            for j in range(i + 1, num_trains):
                model.AddBoolOr([
                    start_times[j] >= end_times[i] + min_headway,
                    start_times[i] >= end_times[j] + min_headway
                ])
        
        # Objective: minimize total delay and prioritize high-priority trains
        delay_vars = []
        for i, schedule in enumerate(schedules):
            scheduled_minutes = schedule.scheduled_arrival.hour * 60 + schedule.scheduled_arrival.minute
            delay_var = model.NewIntVar(0, max_time, f'delay_{i}')
            model.AddMaxEquality(delay_var, [start_times[i] - scheduled_minutes, 0])
            
            # Weight delays by train priority
            priority_weight = schedule.train.get_priority_weight()
            delay_vars.append(delay_var * priority_weight)
        
        model.Minimize(sum(delay_vars))
        
        # Solve
        solver = cp_model.CpSolver()
        solver.parameters.max_time_in_seconds = 30  # 30 second time limit
        
        status = solver.Solve(model)
        
        if status == cp_model.OPTIMAL or status == cp_model.FEASIBLE:
            return self._format_optimization_results(solver, schedules, start_times, end_times)
        else:
            return {"error": "No feasible solution found"}
    
    def _format_optimization_results(self, solver, schedules, start_times, end_times) -> Dict:
        """Format optimization results"""
        optimized_schedules = []
        total_delay = 0
        
        for i, schedule in enumerate(schedules):
            start_minutes = solver.Value(start_times[i])
            end_minutes = solver.Value(end_times[i])
            
            # Convert back to datetime
            base_date = schedule.scheduled_arrival.date()
            optimized_arrival = datetime.combine(base_date, datetime.min.time()) + timedelta(minutes=start_minutes)
            optimized_departure = datetime.combine(base_date, datetime.min.time()) + timedelta(minutes=end_minutes)
            
            # Calculate delay
            original_minutes = schedule.scheduled_arrival.hour * 60 + schedule.scheduled_arrival.minute
            delay = max(0, start_minutes - original_minutes)
            total_delay += delay
            
            optimized_schedules.append({
                'schedule_id': schedule.id,
                'train_number': schedule.train.train_number,
                'original_arrival': schedule.scheduled_arrival.isoformat(),
                'optimized_arrival': optimized_arrival.isoformat(),
                'optimized_departure': optimized_departure.isoformat(),
                'delay_minutes': delay,
                'priority': schedule.train.priority.name
            })
        
        return {
            'optimized_schedules': optimized_schedules,
            'total_delay_minutes': total_delay,
            'optimization_successful': True,
            'timestamp': datetime.now().isoformat()
        }

    def calculate_section_kpis(self, section_id: int, date_from: datetime, date_to: datetime) -> Dict:
        """Calculate KPIs for a section"""
        schedules = Schedule.query.filter(
            Schedule.section_id == section_id,
            Schedule.scheduled_date >= date_from.date(),
            Schedule.scheduled_date <= date_to.date(),
            Schedule.status == 'COMPLETED'
        ).all()
        
        if not schedules:
            return {"error": "No completed schedules found for the period"}
        
        total_trains = len(schedules)
        on_time_trains = sum(1 for s in schedules if s.delay_minutes <= 5)  # ≤5 min considered on time
        total_delay = sum(s.delay_minutes for s in schedules)
        avg_delay = total_delay / total_trains if total_trains > 0 else 0
        
        # Calculate throughput (trains per hour)
        time_diff = (date_to - date_from).total_seconds() / 3600  # hours
        throughput = total_trains / time_diff if time_diff > 0 else 0
        
        return {
            'section_id': section_id,
            'period': {
                'from': date_from.isoformat(),
                'to': date_to.isoformat()
            },
            'total_trains': total_trains,
            'punctuality_rate': on_time_trains / total_trains if total_trains > 0 else 0,
            'average_delay_minutes': avg_delay,
            'total_delay_minutes': total_delay,
            'throughput_per_hour': throughput,
            'on_time_trains': on_time_trains,
            'delayed_trains': total_trains - on_time_trains
        }
