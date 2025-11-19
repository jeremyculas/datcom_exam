"""
Task 3.3: Autonomous Planning Agent with Tool Calling
Main entry point for the planning agent.
"""

import json
from datetime import datetime
from src.agent.planner import PlanningAgent


def format_itinerary(itinerary: dict) -> str:
    """Format itinerary for readable display."""
    output = []
    output.append("\n" + "=" * 70)
    output.append("✈️  TRIP ITINERARY")
    output.append("=" * 70)
    
    if "trip_summary" in itinerary:
        output.append(f"\n📋 Summary: {itinerary['trip_summary']}")
    
    if "destination" in itinerary:
        output.append(f"📍 Destination: {itinerary['destination']}")
    
    if "total_cost" in itinerary:
        output.append(f"💰 Total Cost: NZ${itinerary['total_cost']:.2f}")
        if "budget_remaining" in itinerary:
            output.append(f"💵 Budget Remaining: NZ${itinerary['budget_remaining']:.2f}")
    
    # Flights
    if "flights" in itinerary:
        output.append("\n✈️  FLIGHTS:")
        if isinstance(itinerary["flights"], dict):
            if "outbound" in itinerary["flights"]:
                f = itinerary["flights"]["outbound"]
                output.append(f"  Outbound: {f.get('airline', 'N/A')} at {f.get('time', 'N/A')} - NZ${f.get('cost', 0):.2f}")
            if "return" in itinerary["flights"]:
                f = itinerary["flights"]["return"]
                output.append(f"  Return: {f.get('airline', 'N/A')} at {f.get('time', 'N/A')} - NZ${f.get('cost', 0):.2f}")
    
    # Days
    if "days" in itinerary:
        for day in itinerary["days"]:
            output.append(f"\n📅 DAY {day.get('day_number', '?')} - {day.get('date', 'N/A')}")
            
            if "weather" in day:
                w = day["weather"]
                output.append(f"  🌤️  Weather: {w.get('condition', 'N/A')}, {w.get('temp', 'N/A')}°C")
            
            for period in ["morning", "afternoon", "evening"]:
                if period in day and day[period]:
                    output.append(f"\n  {period.upper()}:")
                    for activity in day[period]:
                        cost_str = f"NZ${activity['cost']:.2f}" if activity.get('cost', 0) > 0 else "Free"
                        output.append(f"    {activity.get('time', '')} - {activity.get('activity', 'N/A')} ({cost_str})")
            
            if "accommodation" in day:
                acc = day["accommodation"]
                output.append(f"  🏨 Accommodation: {acc.get('name', 'N/A')} - NZ${acc.get('cost_per_night', 0):.2f}/night")
    
    output.append("\n" + "=" * 70)
    return "\n".join(output)


def main():
    """Main planning agent interface."""
    agent = PlanningAgent()
    
    print("\n" + "=" * 70)
    print("🌏  AI TRAVEL PLANNING AGENT")
    print("=" * 70)
    print("\nThis agent uses real-time APIs to plan your trip!")
    print("It will:")
    print("  ✓ Check live weather forecasts")
    print("  ✓ Search flights and accommodations")
    print("  ✓ Find attractions and activities")
    print("  ✓ Respect your budget constraints")
    print("\nExample: 'Plan a 2-day trip to Auckland for under NZ$500'")
    print("Type 'exit' to quit\n")
    
    while True:
        user_request = input("\n🗨️  Your request: ").strip()
        
        if not user_request:
            continue
        
        if user_request.lower() in ['exit', 'quit', 'q']:
            print("\n👋 Goodbye!")
            break
        
        # Plan trip
        result = agent.plan_trip(user_request)
        
        # Display formatted itinerary
        if "itinerary" in result:
            print(format_itinerary(result["itinerary"]))
        else:
            print("\n❌ Error: Could not generate itinerary")
            print(json.dumps(result, indent=2))
        
        print(f"\n📊 Agent completed in {result.get('iterations', 0)} reasoning steps")
        
        # Optionally save reasoning log
        import os
        os.makedirs("logs", exist_ok=True)
        log_file = f"logs/planning_log_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(log_file, 'w') as f:
            json.dump(result["reasoning_log"], f, indent=2)
        print(f"💾 Detailed reasoning log saved to {log_file}")


if __name__ == "__main__":
    main()

