"""External tools/APIs for the planning agent."""

import json
import random
import requests
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta


class WeatherTool:
    """Real weather API tool using wttr.in (no API key required)."""
    
    def __init__(self):
        self.base_url = "https://wttr.in"
    
    def get_weather(self, location: str, date: str = None) -> Dict:
        """
        Get weather forecast for a location.
        
        Args:
            location: City name
            date: Date (YYYY-MM-DD) - optional, defaults to today
            
        Returns:
            Weather forecast dictionary
        """
        try:
            # wttr.in provides weather data in JSON format
            url = f"{self.base_url}/{location}?format=j1"
            response = requests.get(url, timeout=5)
            response.raise_for_status()
            
            data = response.json()
            
            # Parse weather data
            current = data.get("current_condition", [{}])[0]
            
            return {
                "location": location,
                "date": date or datetime.now().strftime("%Y-%m-%d"),
                "condition": current.get("weatherDesc", [{}])[0].get("value", "Unknown"),
                "temperature": int(current.get("temp_C", 20)),
                "high": int(current.get("temp_C", 20)) + 3,
                "low": int(current.get("temp_C", 20)) - 3,
                "humidity": current.get("humidity", "N/A"),
                "wind_speed": current.get("windspeedKmph", "N/A")
            }
        except Exception as e:
            print(f"[Weather API Error: {e}] Using fallback data")
            # Fallback to mock data
            return self._get_mock_weather(location, date)
    
    def _get_mock_weather(self, location: str, date: str = None) -> Dict:
        """Fallback mock weather data."""
        conditions = ["Sunny", "Partly Cloudy", "Rainy", "Overcast", "Clear"]
        temps = {
            "Auckland": (18, 25),
            "Wellington": (12, 18),
            "Christchurch": (10, 20),
            "Queenstown": (8, 18)
        }
        
        base_temp = temps.get(location, (15, 22))
        temp = random.randint(base_temp[0], base_temp[1])
        
        return {
            "location": location,
            "date": date or datetime.now().strftime("%Y-%m-%d"),
            "condition": random.choice(conditions),
            "temperature": temp,
            "high": temp + 3,
            "low": temp - 3,
            "humidity": f"{random.randint(50, 80)}%",
            "wind_speed": f"{random.randint(5, 20)} km/h"
        }


class FlightTool:
    """Enhanced mock flight search tool with realistic data."""
    
    def search_flights(self, origin: str, destination: str, date: str, max_price: float = None) -> List[Dict]:
        """
        Search for flights.
        
        Args:
            origin: Origin airport code or city
            destination: Destination airport code or city
            date: Departure date (YYYY-MM-DD)
            max_price: Maximum price filter
            
        Returns:
            List of flight options
        """
        # Enhanced mock flight data
        airlines = {
            "Air New Zealand": {"code": "NZ", "quality": "high"},
            "Jetstar": {"code": "JQ", "quality": "budget"},
            "Qantas": {"code": "QF", "quality": "high"},
            "Virgin Australia": {"code": "VA", "quality": "medium"}
        }
        
        flights = []
        base_price = random.randint(150, 300)
        
        for airline_name, info in airlines.items():
            flight_num = f"{info['code']}{random.randint(100, 999)}"
            price_multiplier = {"high": 1.3, "medium": 1.0, "budget": 0.7}[info["quality"]]
            price = base_price * price_multiplier
            
            departure_hour = random.randint(6, 20)
            duration_hours = random.randint(1, 3)
            
            flights.append({
                "airline": airline_name,
                "flight_number": flight_num,
                "departure_time": f"{departure_hour:02d}:{random.randint(0, 59):02d}",
                "arrival_time": f"{(departure_hour + duration_hours) % 24:02d}:{random.randint(0, 59):02d}",
                "price": round(price, 2),
                "duration": f"{duration_hours}h {random.randint(0, 59)}m",
                "stops": 0 if info["quality"] != "budget" else random.choice([0, 1])
            })
        
        if max_price:
            flights = [f for f in flights if f["price"] <= max_price]
        
        return sorted(flights, key=lambda x: x["price"])


class AttractionsTool:
    """Enhanced mock attractions database with real NZ attractions."""
    
    def __init__(self):
        # Real attractions database for New Zealand cities
        self.attractions_db = {
            "Auckland": [
                {"name": "Sky Tower", "category": "Sightseeing", "price": 32.0, "duration": "2h", "rating": 4.5},
                {"name": "Auckland Museum", "category": "Museum", "price": 25.0, "duration": "3h", "rating": 4.6},
                {"name": "Waiheke Island Ferry", "category": "Tour", "price": 45.0, "duration": "Full Day", "rating": 4.7},
                {"name": "Harbour Bridge Climb", "category": "Adventure", "price": 150.0, "duration": "2h", "rating": 4.8},
                {"name": "Auckland Zoo", "category": "Family", "price": 28.0, "duration": "4h", "rating": 4.3},
                {"name": "Viaduct Harbour", "category": "Sightseeing", "price": 0.0, "duration": "2h", "rating": 4.4},
                {"name": "Cornwall Park", "category": "Park", "price": 0.0, "duration": "2h", "rating": 4.5},
                {"name": "Kelly Tarlton's Aquarium", "category": "Family", "price": 39.0, "duration": "3h", "rating": 4.2},
            ],
            "Wellington": [
                {"name": "Te Papa Museum", "category": "Museum", "price": 0.0, "duration": "3h", "rating": 4.8},
                {"name": "Cable Car", "category": "Sightseeing", "price": 9.0, "duration": "1h", "rating": 4.5},
                {"name": "Zealandia", "category": "Wildlife", "price": 24.0, "duration": "3h", "rating": 4.7},
                {"name": "Mount Victoria Lookout", "category": "Sightseeing", "price": 0.0, "duration": "1h", "rating": 4.6},
                {"name": "Weta Workshop", "category": "Tour", "price": 28.0, "duration": "2h", "rating": 4.9},
            ],
            "Queenstown": [
                {"name": "Skyline Gondola", "category": "Sightseeing", "price": 49.0, "duration": "2h", "rating": 4.7},
                {"name": "Milford Sound Tour", "category": "Tour", "price": 159.0, "duration": "Full Day", "rating": 4.9},
                {"name": "Shotover Jet", "category": "Adventure", "price": 149.0, "duration": "1h", "rating": 4.8},
                {"name": "Lake Wakatipu Walk", "category": "Outdoor", "price": 0.0, "duration": "2h", "rating": 4.6},
            ],
            "Christchurch": [
                {"name": "Botanic Gardens", "category": "Park", "price": 0.0, "duration": "2h", "rating": 4.7},
                {"name": "Canterbury Museum", "category": "Museum", "price": 0.0, "duration": "2h", "rating": 4.5},
                {"name": "Gondola", "category": "Sightseeing", "price": 35.0, "duration": "2h", "rating": 4.6},
                {"name": "Punting on the Avon", "category": "Activity", "price": 30.0, "duration": "30m", "rating": 4.4},
            ]
        }
    
    def search_attractions(self, location: str, category: str = None, max_price: float = None) -> List[Dict]:
        """
        Search for attractions in a location.
        
        Args:
            location: City name
            category: Optional category filter
            max_price: Maximum price filter
            
        Returns:
            List of attractions
        """
        attractions = self.attractions_db.get(location, [])
        
        if category:
            attractions = [a for a in attractions if a["category"].lower() == category.lower()]
        
        if max_price is not None:
            attractions = [a for a in attractions if a["price"] <= max_price]
        
        return sorted(attractions, key=lambda x: x["rating"], reverse=True)


class AccommodationTool:
    """Enhanced mock accommodation search with realistic pricing."""
    
    def search_hotels(self, location: str, check_in: str, check_out: str, max_price_per_night: float = None) -> List[Dict]:
        """
        Search for hotels.
        
        Args:
            location: City name
            check_in: Check-in date (YYYY-MM-DD)
            check_out: Check-out date (YYYY-MM-DD)
            max_price_per_night: Maximum price per night
            
        Returns:
            List of hotel options
        """
        # City-specific pricing
        base_prices = {
            "Auckland": {"budget": 80, "mid": 150, "luxury": 280},
            "Wellington": {"budget": 75, "mid": 140, "luxury": 250},
            "Queenstown": {"budget": 100, "mid": 180, "luxury": 350},
            "Christchurch": {"budget": 70, "mid": 130, "luxury": 220}
        }
        
        prices = base_prices.get(location, {"budget": 80, "mid": 150, "luxury": 280})
        
        hotels = [
            {
                "name": f"{location} Budget Inn",
                "price_per_night": prices["budget"],
                "rating": 3.5,
                "location": "City Center",
                "amenities": ["WiFi", "Breakfast"]
            },
            {
                "name": f"{location} Central Hotel",
                "price_per_night": prices["mid"],
                "rating": 4.2,
                "location": "City Center",
                "amenities": ["WiFi", "Breakfast", "Gym", "Pool"]
            },
            {
                "name": f"{location} Luxury Resort",
                "price_per_night": prices["luxury"],
                "rating": 4.7,
                "location": "Waterfront",
                "amenities": ["WiFi", "Breakfast", "Gym", "Pool", "Spa", "Restaurant"]
            },
        ]
        
        if max_price_per_night:
            hotels = [h for h in hotels if h["price_per_night"] <= max_price_per_night]
        
        return sorted(hotels, key=lambda x: x["rating"], reverse=True)


def get_tool_schema() -> List[Dict]:
    """Get tool schemas for OpenAI function calling."""
    return [
        {
            "type": "function",
            "function": {
                "name": "search_flights",
                "description": "Search for flights between two cities with pricing and schedule information",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "origin": {"type": "string", "description": "Origin airport code or city"},
                        "destination": {"type": "string", "description": "Destination airport code or city"},
                        "date": {"type": "string", "description": "Departure date (YYYY-MM-DD)"},
                        "max_price": {"type": "number", "description": "Maximum price in NZD"}
                    },
                    "required": ["origin", "destination", "date"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "get_weather",
                "description": "Get real-time weather forecast for a location",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "location": {"type": "string", "description": "City name"},
                        "date": {"type": "string", "description": "Date (YYYY-MM-DD)"}
                    },
                    "required": ["location"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "search_attractions",
                "description": "Search for tourist attractions, activities and points of interest",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "location": {"type": "string", "description": "City name"},
                        "category": {"type": "string", "description": "Category (Museum, Sightseeing, Tour, Adventure, etc.)"},
                        "max_price": {"type": "number", "description": "Maximum price in NZD"}
                    },
                    "required": ["location"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "search_hotels",
                "description": "Search for hotels and accommodation options",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "location": {"type": "string", "description": "City name"},
                        "check_in": {"type": "string", "description": "Check-in date (YYYY-MM-DD)"},
                        "check_out": {"type": "string", "description": "Check-out date (YYYY-MM-DD)"},
                        "max_price_per_night": {"type": "number", "description": "Maximum price per night in NZD"}
                    },
                    "required": ["location", "check_in", "check_out"]
                }
            }
        }
    ]
