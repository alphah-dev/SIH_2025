#!/usr/bin/env python3
"""
Add More Sample Entries for Railway Traffic Control System
Comprehensive data for impressive hackathon demo
"""
import sys
from datetime import datetime, timedelta, date
from app import create_app
from app.utils.database import db
from app.models.train import Train, TrainType, TrainPriority, TrainStatus
from app.models.section import Section, SectionType, SignalType
from app.models.route import Route, RouteSection
from app.models.schedule import Schedule, ScheduleStatus

def add_comprehensive_data():
    """Add comprehensive sample data for demo"""
    print("🚂 Adding comprehensive sample data for Railway Traffic Control System...")
    
    app = create_app('development')
    
    with app.app_context():
        
        # =============================================
        # 1. ADD MORE TRAINS (Total will be 8 trains)
        # =============================================
        
        new_trains = [
            # Express Trains
            Train(
                train_number="12005",
                name="Kalka Shatabdi",
                train_type=TrainType.EXPRESS,
                priority=TrainPriority.HIGH,
                max_speed=140,
                length=400,
                weight=750
            ),
            Train(
                train_number="12006",
                name="Jan Shatabdi Express",
                train_type=TrainType.EXPRESS,
                priority=TrainPriority.MEDIUM,
                max_speed=130,
                length=420,
                weight=800
            ),
            
            # Freight Trains
            Train(
                train_number="52001",
                name="Goods Special",
                train_type=TrainType.FREIGHT,
                priority=TrainPriority.LOW,
                max_speed=75,
                length=800,
                weight=2500
            ),
            Train(
                train_number="52002",
                name="Container Express",
                train_type=TrainType.FREIGHT,
                priority=TrainPriority.MEDIUM,
                max_speed=100,
                length=1000,
                weight=3000
            ),
            
            # Suburban Trains
            Train(
                train_number="64501",
                name="Delhi EMU Local",
                train_type=TrainType.SUBURBAN,
                priority=TrainPriority.MEDIUM,
                max_speed=80,
                length=200,
                weight=300
            )
        ]
        
        # ==============================================
        # 2. ADD MORE RAILWAY SECTIONS (Total will be 6)
        # ==============================================
        
        new_sections = [
            Section(
                section_code="MBD-RMU-03",
                name="Moradabad-Rampur Section",
                section_type=SectionType.DOUBLE_LINE,
                signal_type=SignalType.AUTOMATIC,
                length=45.2,
                max_speed_limit=130,
                max_trains=5,
                min_headway=4,
                from_station="Moradabad",
                to_station="Rampur"
            ),
            Section(
                section_code="RMU-BE-04",
                name="Rampur-Bareilly Section", 
                section_type=SectionType.SINGLE_LINE,
                signal_type=SignalType.SEMI_AUTOMATIC,
                length=38.8,
                max_speed_limit=110,
                max_trains=3,
                min_headway=6,
                from_station="Rampur",
                to_station="Bareilly"
            ),
            Section(
                section_code="BE-LKO-05",
                name="Bareilly-Lucknow Section",
                section_type=SectionType.DOUBLE_LINE,
                signal_type=SignalType.AUTOMATIC,
                length=195.5,
                max_speed_limit=140,
                max_trains=6,
                min_headway=3,
                from_station="Bareilly",
                to_station="Lucknow"
            ),
            Section(
                section_code="LKO-CNB-06",
                name="Lucknow-Kanpur Section",
                section_type=SectionType.MULTIPLE_LINE,
                signal_type=SignalType.AUTOMATIC,
                length=74.3,
                max_speed_limit=160,
                max_trains=8,
                min_headway=2,
                from_station="Lucknow",
                to_station="Kanpur"
            )
        ]
        
        # ==============================================
        # 3. ADD ROUTES CONNECTING SECTIONS
        # ==============================================
        
        new_routes = [
            Route(
                route_code="DEL-LKO-R01",
                name="Delhi-Lucknow Main Route",
                origin_station="New Delhi",
                destination_station="Lucknow",
                total_distance=500.0,
                estimated_duration=480  # 8 hours
            ),
            Route(
                route_code="GZB-CNB-R02", 
                name="Ghaziabad-Kanpur Route",
                origin_station="Ghaziabad",
                destination_station="Kanpur",
                total_distance=430.0,
                estimated_duration=420  # 7 hours
            ),
            Route(
                route_code="MBD-BE-R03",
                name="Moradabad-Bareilly Route", 
                origin_station="Moradabad",
                destination_station="Bareilly",
                total_distance=84.0,
                estimated_duration=90  # 1.5 hours
            )
        ]
        
        # ==============================================
        # 4. ADD SAMPLE SCHEDULES FOR DEMO
        # ==============================================
        
        today = date.today()
        base_time = datetime.combine(today, datetime.min.time().replace(hour=8, minute=0))
        
        # Create schedules that will show conflicts and optimization opportunities
        sample_schedules = [
            # Schedule 1: High priority train
            Schedule(
                train_id=1,  # Shatabdi Express
                route_id=1,  # Will be assigned after route creation
                section_id=1,  # Delhi-Ghaziabad
                scheduled_date=today,
                scheduled_arrival=base_time + timedelta(hours=1),
                scheduled_departure=base_time + timedelta(hours=1, minutes=30),
                status=ScheduleStatus.CONFIRMED
            ),
            # Schedule 2: Overlapping train (will create conflict)
            Schedule(
                train_id=2,  # Rajdhani Express 
                route_id=1,
                section_id=1,  # Same section - will create conflict
                scheduled_date=today,
                scheduled_arrival=base_time + timedelta(hours=1, minutes=15),
                scheduled_departure=base_time + timedelta(hours=1, minutes=45),
                status=ScheduleStatus.PENDING
            ),
            # Schedule 3: Freight train with lower priority
            Schedule(
                train_id=6,  # Goods Special (to be created)
                route_id=2,
                section_id=2,  # Different section
                scheduled_date=today,
                scheduled_arrival=base_time + timedelta(hours=2),
                scheduled_departure=base_time + timedelta(hours=3),
                status=ScheduleStatus.CONFIRMED
            )
        ]
        
        # ==============================================
        # 5. ADD ALL DATA TO DATABASE
        # ==============================================
        
        try:
            # Add trains
            for train in new_trains:
                db.session.add(train)
            print(f"✅ Added {len(new_trains)} new trains")
            
            # Add sections
            for section in new_sections:
                db.session.add(section)
            print(f"✅ Added {len(new_sections)} new sections")
            
            # Add routes
            for route in new_routes:
                db.session.add(route)
            print(f"✅ Added {len(new_routes)} new routes")
            
            # Commit to get IDs for schedules
            db.session.commit()
            
            # Update schedule route_ids with actual IDs
            route_ids = [r.id for r in Route.query.all()]
            for i, schedule in enumerate(sample_schedules):
                if i < len(route_ids):
                    schedule.route_id = route_ids[i % len(route_ids)]
                db.session.add(schedule)
            
            print(f"✅ Added {len(sample_schedules)} sample schedules")
            
            # Final commit
            db.session.commit()
            
            # ==============================================
            # 6. PRINT SUMMARY
            # ==============================================
            
            total_trains = Train.query.count()
            total_sections = Section.query.count() 
            total_routes = Route.query.count()
            total_schedules = Schedule.query.count()
            
            print("\n🎯 DATABASE EXPANSION COMPLETE!")
            print("="*50)
            print(f"📊 Total Trains: {total_trains}")
            print(f"🛤️  Total Sections: {total_sections}") 
            print(f"🗺️  Total Routes: {total_routes}")
            print(f"📅 Total Schedules: {total_schedules}")
            print("="*50)
            
            # Print train breakdown by type
            express_count = Train.query.filter_by(train_type=TrainType.EXPRESS).count()
            freight_count = Train.query.filter_by(train_type=TrainType.FREIGHT).count()
            passenger_count = Train.query.filter_by(train_type=TrainType.PASSENGER).count()
            suburban_count = Train.query.filter_by(train_type=TrainType.SUBURBAN).count()
            
            print("🚂 TRAIN FLEET COMPOSITION:")
            print(f"   Express Trains: {express_count}")
            print(f"   Freight Trains: {freight_count}")
            print(f"   Passenger Trains: {passenger_count}")
            print(f"   Suburban Trains: {suburban_count}")
            
            # Print section types
            double_line = Section.query.filter_by(section_type=SectionType.DOUBLE_LINE).count()
            single_line = Section.query.filter_by(section_type=SectionType.SINGLE_LINE).count()
            multi_line = Section.query.filter_by(section_type=SectionType.MULTIPLE_LINE).count()
            
            print("\n🛤️  INFRASTRUCTURE BREAKDOWN:")
            print(f"   Double Line Sections: {double_line}")
            print(f"   Single Line Sections: {single_line}")
            print(f"   Multiple Line Sections: {multi_line}")
            
            print("\n🎉 Your Railway Traffic Control System is now loaded with")
            print("   comprehensive data for an impressive hackathon demo!")
            
            return True
            
        except Exception as e:
            db.session.rollback()
            print(f"❌ Error adding data: {str(e)}")
            return False

if __name__ == '__main__':
    success = add_comprehensive_data()
    if success:
        print("\n🚀 Ready for SIH 2025 presentation!")
        print("   Restart your Flask server to see all the new data.")
    else:
        print("\n❌ Data addition failed. Check the errors above.")
