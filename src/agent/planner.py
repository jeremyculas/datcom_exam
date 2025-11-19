"""Autonomous planning agent with tool calling."""

import json
from typing import List, Dict, Any
from openai import OpenAI
from src.chat.config import OPENAI_BASE_URL, OPENAI_API_KEY, MODEL_NAME
from src.agent.tools import (
    FlightTool,
    WeatherTool,
    AttractionsTool,
    AccommodationTool,
    get_tool_schema
)
from src.utils.metrics_logger import MetricsLogger


class PlanningAgent:
    """Autonomous agent that plans trips using tool calling."""
    
    def __init__(self):
        """Initialize planning agent."""
        self.client = OpenAI(
            base_url=OPENAI_BASE_URL,
            api_key=OPENAI_API_KEY
        )
        
        # Initialize tools
        self.flight_tool = FlightTool()
        self.weather_tool = WeatherTool()
        self.attractions_tool = AttractionsTool()
        self.accommodation_tool = AccommodationTool()
        
        # Tool mapping
        self.tool_map = {
            "search_flights": self.flight_tool.search_flights,
            "get_weather": self.weather_tool.get_weather,
            "search_attractions": self.attractions_tool.search_attractions,
            "search_hotels": self.accommodation_tool.search_hotels
        }
        
        # Reasoning log
        self.reasoning_log = []
        
        # Metrics logger
        self.metrics_logger = MetricsLogger()
    
    def _execute_tool(self, tool_name: str, arguments: Dict) -> Any:
        """
        Execute a tool call.
        
        Args:
            tool_name: Name of the tool
            arguments: Tool arguments
            
        Returns:
            Tool result
        """
        if tool_name not in self.tool_map:
            return {"error": f"Unknown tool: {tool_name}"}
        
        try:
            result = self.tool_map[tool_name](**arguments)
            self.reasoning_log.append({
                "action": "tool_call",
                "tool": tool_name,
                "arguments": arguments,
                "result": result
            })
            return result
        except Exception as e:
            error_msg = f"Error executing {tool_name}: {str(e)}"
            self.reasoning_log.append({
                "action": "tool_error",
                "tool": tool_name,
                "error": error_msg
            })
            return {"error": error_msg}
    
    def plan_trip(self, user_request: str, max_iterations: int = 10) -> Dict:
        """
        Plan a trip based on user request.
        
        Args:
            user_request: Natural language trip request
            max_iterations: Maximum number of agent iterations
            
        Returns:
            Dictionary with itinerary and reasoning log
        """
        self.reasoning_log = []
        
        # Initialize scratch-pad for constraint tracking
        print("\n" + "="*60)
        print("🧠 AGENT REASONING & SCRATCH-PAD")
        print("="*60)
        
        messages = [
            {
                "role": "system",
                "content": """You are a helpful travel planning assistant with access to real-time tools.

IMPORTANT INSTRUCTIONS:
1. First, think step-by-step and extract constraints from user request
2. Call tools to gather information (you MUST call at least 2 different tools)
3. Track budget carefully - never exceed the user's budget limit
4. Use weather data to inform your recommendations
5. After gathering data, synthesize a final itinerary

THINKING PROCESS (verbalize each step):
- Parse constraints: budget, dates, location, preferences
- Calculate what you can afford (flights + accommodation + activities)
- Use tools to find options
- Select best options within budget
- Create final itinerary

REQUIRED TOOLS (call at least 2):
- search_flights: Find flight options
- get_weather: Check weather forecast
- search_attractions: Find things to do
- search_hotels: Find accommodation

Final itinerary must be JSON in this exact format:
{
    "trip_summary": "Brief description",
    "destination": "City name",
    "total_cost": 0.0,
    "budget_remaining": 0.0,
    "days": [
        {
            "day_number": 1,
            "date": "YYYY-MM-DD",
            "weather": {"condition": "...", "temp": 20},
            "morning": [{"time": "09:00", "activity": "...", "cost": 0.0}],
            "afternoon": [{"time": "13:00", "activity": "...", "cost": 0.0}],
            "evening": [{"time": "18:00", "activity": "...", "cost": 0.0}],
            "accommodation": {"name": "...", "cost_per_night": 0.0}
        }
    ],
    "flights": {
        "outbound": {"airline": "...", "time": "...", "cost": 0.0},
        "return": {"airline": "...", "time": "...", "cost": 0.0}
    },
    "estimated_meals": 0.0,
    "estimated_transport": 0.0
}"""
            },
            {"role": "user", "content": user_request}
        ]
        
        iteration = 0
        
        while iteration < max_iterations:
            iteration += 1
            
            # Get agent response
            response = self.client.chat.completions.create(
                model=MODEL_NAME,
                messages=messages,
                tools=get_tool_schema(),
                tool_choice="auto"
            )
            
            message = response.choices[0].message
            messages.append(message)
            
            # Log reasoning
            if message.content:
                self.reasoning_log.append({
                    "iteration": iteration,
                    "type": "reasoning",
                    "content": message.content
                })
                print(f"\n💭 [Step {iteration}] Agent Reasoning:")
                print(f"   {message.content[:200]}..." if len(message.content) > 200 else f"   {message.content}")
            
            # Check if agent wants to call tools
            if message.tool_calls:
                print(f"\n🔧 [Step {iteration}] Calling {len(message.tool_calls)} tool(s):")
                for tool_call in message.tool_calls:
                    tool_name = tool_call.function.name
                    tool_args = json.loads(tool_call.function.arguments)
                    
                    print(f"   → {tool_name}({json.dumps(tool_args, indent=2)})")
                    
                    # Execute tool
                    tool_result = self._execute_tool(tool_name, tool_args)
                    
                    # Print result summary
                    if isinstance(tool_result, list):
                        print(f"   ✓ Returned {len(tool_result)} results")
                    elif isinstance(tool_result, dict) and "error" not in tool_result:
                        print(f"   ✓ Success")
                    elif isinstance(tool_result, dict) and "error" in tool_result:
                        print(f"   ✗ Error: {tool_result['error']}")
                    
                    # Add tool result to conversation
                    messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "name": tool_name,
                        "content": json.dumps(tool_result)
                    })
            else:
                # No more tool calls, agent should provide final answer
                final_response = message.content
                
                # Try to extract JSON itinerary
                try:
                    # Look for JSON in the response
                    json_start = final_response.find('{')
                    json_end = final_response.rfind('}') + 1
                    if json_start >= 0 and json_end > json_start:
                        itinerary_json = final_response[json_start:json_end]
                        itinerary = json.loads(itinerary_json)
                    else:
                        itinerary = {"raw_response": final_response}
                except json.JSONDecodeError:
                    itinerary = {"raw_response": final_response}
                
                # Log metrics for dashboard
                tool_calls_count = len([log for log in self.reasoning_log if log.get("action") == "tool_call"])
                self.metrics_logger.log_agent_metrics({
                    "success": "error" not in itinerary,
                    "iterations": iteration,
                    "tool_calls": tool_calls_count
                })
                
                return {
                    "itinerary": itinerary,
                    "reasoning_log": self.reasoning_log,
                    "iterations": iteration
                }
        
        # Log failure metrics
        tool_calls_count = len([log for log in self.reasoning_log if log.get("action") == "tool_call"])
        self.metrics_logger.log_agent_metrics({
            "success": False,
            "iterations": iteration,
            "tool_calls": tool_calls_count
        })
        
        return {
            "itinerary": {"error": "Max iterations reached"},
            "reasoning_log": self.reasoning_log,
            "iterations": iteration
        }

