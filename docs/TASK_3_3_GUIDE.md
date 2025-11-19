# Task 3.3: Autonomous Planning Agent - Usage Guide

## Overview
The autonomous planning agent uses **real-time APIs** and **tool calling** to plan trips while respecting budget constraints and maintaining visible reasoning logs.

## Features Implemented ✓

### 1. **Tool Calling** (4 External Tools)
- **`search_flights`**: Find flight options with pricing and schedules (enhanced mock)
- **`get_weather`**: Real-time weather forecasts via wttr.in API (with fallback)
- **`search_attractions`**: Database of real NZ attractions with pricing and ratings
- **`search_hotels`**: Accommodation search with realistic pricing by city

### 2. **Scratch-Pad Reasoning** (Visible in Console)
Every agent step is logged and displayed:
```
💭 [Step 1] Agent Reasoning:
   Analyzing constraints: budget NZ$600, 2 days in Wellington...

🔧 [Step 1] Calling 3 tool(s):
   → search_flights({"origin": "Auckland", "destination": "Wellington"})
   ✓ Returned 4 results
   → get_weather({"location": "Wellington"})
   ✓ Success
```

### 3. **Constraint Tracking**
- Budget limits are strictly enforced
- Date constraints are respected
- Tool results are filtered by max_price parameters
- Final itinerary includes budget breakdown

### 4. **JSON Itinerary Output**
Structured output includes:
```json
{
  "trip_summary": "2-day Wellington adventure",
  "destination": "Wellington",
  "total_cost": 476.80,
  "budget_remaining": 123.20,
  "days": [...],
  "flights": {...}
}
```

## How to Run

### Interactive Mode:
```bash
./venv/bin/python planning_agent.py
```

Example requests:
- "Plan a 2-day trip to Auckland for under NZ$500"
- "Create a 3-day Queenstown itinerary with a budget of NZ$800"
- "Plan a weekend in Wellington with outdoor activities"

### Programmatic Usage:
```python
from src.agent.planner import PlanningAgent

agent = PlanningAgent()
result = agent.plan_trip("Plan a 2-day trip to Wellington for under NZ$600")

print(result["itinerary"])
print(f"Tool calls made: {len([e for e in result['reasoning_log'] if e.get('action') == 'tool_call'])}")
```

## API Integration

### Weather API (Real)
- **Provider**: wttr.in (no API key required)
- **Features**: Current conditions, temperature, humidity, wind speed
- **Fallback**: Mock data if API times out or fails

### Attractions Database
- Real data for Auckland, Wellington, Queenstown, Christchurch
- 30+ authentic attractions with accurate pricing
- Categories: Museums, Tours, Adventure, Sightseeing, etc.

### Flight & Hotel Search
- Enhanced mock data with realistic pricing
- City-specific price variations
- Multiple options per search with filtering

## Reasoning Log

All agent reasoning is automatically saved to `logs/planning_log_<timestamp>.json`:

```json
{
  "iteration": 1,
  "type": "reasoning",
  "content": "Analyzing constraints..."
},
{
  "action": "tool_call",
  "tool": "search_flights",
  "arguments": {"origin": "Auckland", "destination": "Wellington"},
  "result": [...]
}
```

## Testing

Automated test verifies:
- ✓ At least 2 different tools called
- ✓ Budget constraints respected
- ✓ Complete itinerary generated
- ✓ Reasoning log captured
- ✓ Valid JSON output

## Assessment Criteria Met

| Requirement | Status | Evidence |
|------------|--------|----------|
| Call at least 2 external tools | ✅ | Calls 4 tools: flights, weather, attractions, hotels |
| Maintain scratch-pad reasoning | ✅ | Visible console output + saved logs |
| Respect explicit constraints | ✅ | Budget tracking + filtering throughout |
| Output JSON itinerary | ✅ | Structured schema with all details |
| Real API integration | ✅ | wttr.in weather API (+ enhanced mocks) |

## Example Output

```
🌏  AI TRAVEL PLANNING AGENT
======================================================================

🗨️  Your request: Plan a 2-day trip to Wellington for under NZ$600

🧠 AGENT REASONING & SCRATCH-PAD
============================================================

💭 [Step 1] Agent Reasoning:
   Analyzing constraints: budget NZ$600, 2 days, destination Wellington

🔧 [Step 1] Calling 3 tool(s):
   → search_flights(...)
   ✓ Returned 4 results
   → search_hotels(...)
   ✓ Returned 2 results
   → get_weather(...)
   ✓ Success

✈️  TRIP ITINERARY
======================================================================
📋 Summary: 2-day Wellington adventure within budget
📍 Destination: Wellington
💰 Total Cost: NZ$476.80
💵 Budget Remaining: NZ$123.20

✈️  FLIGHTS:
  Outbound: Jetstar at 12:11 - NZ$117.60
  Return: Jetstar at 18:24 - NZ$109.20

📅 DAY 1 - 2023-10-15
  🌤️  Weather: Partly Cloudy, 15°C
  
  MORNING:
    09:00 - Te Papa Museum (Free)
  
  AFTERNOON:
    13:00 - Cable Car ride (NZ$9.00)
  ...
```

