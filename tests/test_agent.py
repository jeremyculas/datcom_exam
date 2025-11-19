"""Tests for Task 3.3: Autonomous Planning Agent."""

import pytest
from src.agent.tools import FlightTool, WeatherTool, AttractionsTool, AccommodationTool


class TestFlightTool:
    """Test flight search tool."""
    
    def test_search_flights(self):
        """Test flight search."""
        tool = FlightTool()
        flights = tool.search_flights("AKL", "WLG", "2024-01-01")
        
        assert len(flights) > 0
        assert all("airline" in f for f in flights)
        assert all("price" in f for f in flights)
    
    def test_search_flights_with_price_filter(self):
        """Test flight search with price filter."""
        tool = FlightTool()
        flights = tool.search_flights("AKL", "WLG", "2024-01-01", max_price=200.0)
        
        assert all(f["price"] <= 200.0 for f in flights)


class TestWeatherTool:
    """Test weather tool."""
    
    def test_get_weather(self):
        """Test weather retrieval."""
        tool = WeatherTool()
        weather = tool.get_weather("Auckland", "2024-01-01")
        
        assert "location" in weather
        assert "temperature" in weather
        assert "condition" in weather


class TestAttractionsTool:
    """Test attractions tool."""
    
    def test_search_attractions(self):
        """Test attraction search."""
        tool = AttractionsTool()
        attractions = tool.search_attractions("Auckland")
        
        assert len(attractions) > 0
        assert all("name" in a for a in attractions)
        assert all("price" in a for a in attractions)
    
    def test_search_attractions_with_filter(self):
        """Test attraction search with filters."""
        tool = AttractionsTool()
        attractions = tool.search_attractions("Auckland", category="Museum", max_price=30.0)
        
        assert all(a["category"] == "Museum" for a in attractions)
        assert all(a["price"] <= 30.0 for a in attractions)

