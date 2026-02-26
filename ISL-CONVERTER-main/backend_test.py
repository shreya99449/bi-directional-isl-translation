#!/usr/bin/env python3
"""
Backend API Testing for Beyond ISL Translator
Tests all ISL API endpoints with comprehensive validation
"""

import requests
import json
import sys
import time
from typing import Dict, Any
import base64

# Get backend URL from frontend .env file
def get_backend_url():
    try:
        with open('/app/frontend/.env', 'r') as f:
            for line in f:
                if line.startswith('REACT_APP_BACKEND_URL='):
                    return line.split('=', 1)[1].strip()
    except Exception as e:
        print(f"Error reading frontend .env: {e}")
    return "https://gesture-translate-8.preview.emergentagent.com"

BASE_URL = get_backend_url()
API_BASE = f"{BASE_URL}/api"

class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'

def print_test_header(test_name: str):
    print(f"\n{Colors.BLUE}{Colors.BOLD}{'='*60}{Colors.ENDC}")
    print(f"{Colors.BLUE}{Colors.BOLD}Testing: {test_name}{Colors.ENDC}")
    print(f"{Colors.BLUE}{Colors.BOLD}{'='*60}{Colors.ENDC}")

def print_success(message: str):
    print(f"{Colors.GREEN}✅ {message}{Colors.ENDC}")

def print_error(message: str):
    print(f"{Colors.RED}❌ {message}{Colors.ENDC}")

def print_warning(message: str):
    print(f"{Colors.YELLOW}⚠️  {message}{Colors.ENDC}")

def print_info(message: str):
    print(f"{Colors.BLUE}ℹ️  {message}{Colors.ENDC}")

def test_root_endpoint():
    """Test the root API endpoint (GET /api/)"""
    print_test_header("Root API Endpoint")
    
    try:
        response = requests.get(f"{API_BASE}/", timeout=10)
        
        print_info(f"URL: {API_BASE}/")
        print_info(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print_info(f"Response: {json.dumps(data, indent=2)}")
            
            if "message" in data and "Beyond - ISL Translator API" in data["message"]:
                print_success("Root endpoint working correctly")
                return True
            else:
                print_error("Root endpoint response format incorrect")
                return False
        else:
            print_error(f"Root endpoint failed with status {response.status_code}")
            print_error(f"Response: {response.text}")
            return False
            
    except requests.exceptions.RequestException as e:
        print_error(f"Request failed: {str(e)}")
        return False
    except Exception as e:
        print_error(f"Unexpected error: {str(e)}")
        return False

def test_text_to_isl():
    """Test text-to-ISL conversion (POST /api/isl/text-to-isl)"""
    print_test_header("Text-to-ISL Conversion")
    
    test_text = "hello world"
    payload = {
        "text": test_text,
        "language": "en"
    }
    
    try:
        response = requests.post(
            f"{API_BASE}/isl/text-to-isl",
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=10
        )
        
        print_info(f"URL: {API_BASE}/isl/text-to-isl")
        print_info(f"Payload: {json.dumps(payload, indent=2)}")
        print_info(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print_info(f"Response: {json.dumps(data, indent=2)}")
            
            # Validate response structure
            required_fields = ["signs", "total_duration", "total_signs", "session_id"]
            missing_fields = [field for field in required_fields if field not in data]
            
            if missing_fields:
                print_error(f"Missing required fields: {missing_fields}")
                return False
            
            # Validate signs structure
            if not isinstance(data["signs"], list) or len(data["signs"]) == 0:
                print_error("Signs should be a non-empty list")
                return False
            
            # Check first sign structure
            first_sign = data["signs"][0]
            sign_required_fields = ["word", "type", "video_url", "duration"]
            missing_sign_fields = [field for field in sign_required_fields if field not in first_sign]
            
            if missing_sign_fields:
                print_error(f"Missing sign fields: {missing_sign_fields}")
                return False
            
            # Validate video URLs contain correct base URL
            for sign in data["signs"]:
                if not sign["video_url"].startswith(BASE_URL):
                    print_error(f"Video URL doesn't use correct base URL: {sign['video_url']}")
                    return False
            
            print_success("Text-to-ISL conversion working correctly")
            print_info(f"Generated {data['total_signs']} signs with total duration {data['total_duration']}s")
            return True
            
        else:
            print_error(f"Text-to-ISL failed with status {response.status_code}")
            print_error(f"Response: {response.text}")
            return False
            
    except requests.exceptions.RequestException as e:
        print_error(f"Request failed: {str(e)}")
        return False
    except Exception as e:
        print_error(f"Unexpected error: {str(e)}")
        return False

def test_available_signs():
    """Test available signs endpoint (GET /api/isl/available-signs)"""
    print_test_header("Available Signs Endpoint")
    
    try:
        response = requests.get(f"{API_BASE}/isl/available-signs", timeout=10)
        
        print_info(f"URL: {API_BASE}/isl/available-signs")
        print_info(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print_info(f"Response structure: {list(data.keys())}")
            
            # Validate response structure
            required_fields = ["words", "alphabet", "total_count", "videos_available"]
            missing_fields = [field for field in required_fields if field not in data]
            
            if missing_fields:
                print_error(f"Missing required fields: {missing_fields}")
                return False
            
            # Validate data types
            if not isinstance(data["words"], list):
                print_error("Words should be a list")
                return False
            
            if not isinstance(data["alphabet"], list):
                print_error("Alphabet should be a list")
                return False
            
            if not isinstance(data["total_count"], int):
                print_error("Total count should be an integer")
                return False
            
            print_success("Available signs endpoint working correctly")
            print_info(f"Available words: {len(data['words'])}")
            print_info(f"Alphabet letters: {len(data['alphabet'])}")
            print_info(f"Total signs: {data['total_count']}")
            return True
            
        else:
            print_error(f"Available signs failed with status {response.status_code}")
            print_error(f"Response: {response.text}")
            return False
            
    except requests.exceptions.RequestException as e:
        print_error(f"Request failed: {str(e)}")
        return False
    except Exception as e:
        print_error(f"Unexpected error: {str(e)}")
        return False

def test_isl_stats():
    """Test ISL stats endpoint (GET /api/isl/stats)"""
    print_test_header("ISL Stats Endpoint")
    
    try:
        response = requests.get(f"{API_BASE}/isl/stats", timeout=10)
        
        print_info(f"URL: {API_BASE}/isl/stats")
        print_info(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print_info(f"Response: {json.dumps(data, indent=2)}")
            
            # Validate response structure
            required_fields = ["total_recognitions", "total_translations", "available_words", 
                             "available_letters", "total_signs", "videos_available"]
            missing_fields = [field for field in required_fields if field not in data]
            
            if missing_fields:
                print_error(f"Missing required fields: {missing_fields}")
                return False
            
            # Validate data types
            for field in ["total_recognitions", "total_translations", "available_words", 
                         "available_letters", "total_signs"]:
                if not isinstance(data[field], int):
                    print_error(f"{field} should be an integer")
                    return False
            
            print_success("ISL stats endpoint working correctly")
            print_info(f"Total translations: {data['total_translations']}")
            print_info(f"Total recognitions: {data['total_recognitions']}")
            return True
            
        else:
            print_error(f"ISL stats failed with status {response.status_code}")
            print_error(f"Response: {response.text}")
            return False
            
    except requests.exceptions.RequestException as e:
        print_error(f"Request failed: {str(e)}")
        return False
    except Exception as e:
        print_error(f"Unexpected error: {str(e)}")
        return False

def test_video_placeholder():
    """Test video placeholder serving (GET /api/isl/isl-video/hello)"""
    print_test_header("Video Placeholder Serving")
    
    try:
        response = requests.get(f"{API_BASE}/isl/isl-video/hello", timeout=10)
        
        print_info(f"URL: {API_BASE}/isl/isl-video/hello")
        print_info(f"Status Code: {response.status_code}")
        print_info(f"Content-Type: {response.headers.get('Content-Type', 'Not set')}")
        
        if response.status_code == 200:
            content_type = response.headers.get('Content-Type', '')
            
            # Should return either video/mp4 or image/svg+xml (placeholder)
            if 'video/mp4' in content_type:
                print_success("Video file served successfully")
                print_info(f"Content length: {len(response.content)} bytes")
                return True
            elif 'image/svg+xml' in content_type:
                print_success("SVG placeholder served successfully")
                # Validate SVG content
                svg_content = response.text
                if 'ISL Sign Animation' in svg_content and 'HELLO' in svg_content:
                    print_info("SVG placeholder contains expected content")
                    return True
                else:
                    print_error("SVG placeholder missing expected content")
                    return False
            else:
                print_error(f"Unexpected content type: {content_type}")
                return False
            
        else:
            print_error(f"Video placeholder failed with status {response.status_code}")
            print_error(f"Response: {response.text}")
            return False
            
    except requests.exceptions.RequestException as e:
        print_error(f"Request failed: {str(e)}")
        return False
    except Exception as e:
        print_error(f"Unexpected error: {str(e)}")
        return False

def test_refresh_mapping():
    """Test refresh mapping endpoint (POST /api/isl/refresh-mapping)"""
    print_test_header("Refresh Mapping Endpoint")
    
    try:
        response = requests.post(f"{API_BASE}/isl/refresh-mapping", timeout=10)
        
        print_info(f"URL: {API_BASE}/isl/refresh-mapping")
        print_info(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print_info(f"Response: {json.dumps(data, indent=2)}")
            
            # Validate response structure
            required_fields = ["message", "videos_available", "total_signs"]
            missing_fields = [field for field in required_fields if field not in data]
            
            if missing_fields:
                print_error(f"Missing required fields: {missing_fields}")
                return False
            
            if "refreshed successfully" not in data["message"]:
                print_error("Unexpected message in response")
                return False
            
            print_success("Refresh mapping endpoint working correctly")
            print_info(f"Total signs after refresh: {data['total_signs']}")
            return True
            
        else:
            print_error(f"Refresh mapping failed with status {response.status_code}")
            print_error(f"Response: {response.text}")
            return False
            
    except requests.exceptions.RequestException as e:
        print_error(f"Request failed: {str(e)}")
        return False
    except Exception as e:
        print_error(f"Unexpected error: {str(e)}")
        return False

def run_all_tests():
    """Run all backend API tests"""
    print(f"{Colors.BOLD}{Colors.BLUE}")
    print("=" * 80)
    print("BEYOND ISL TRANSLATOR - BACKEND API TESTING")
    print("=" * 80)
    print(f"{Colors.ENDC}")
    
    print_info(f"Testing backend at: {BASE_URL}")
    print_info(f"API base URL: {API_BASE}")
    
    tests = [
        ("Root API Endpoint", test_root_endpoint),
        ("Text-to-ISL Conversion", test_text_to_isl),
        ("Available Signs", test_available_signs),
        ("ISL Stats", test_isl_stats),
        ("Video Placeholder", test_video_placeholder),
        ("Refresh Mapping", test_refresh_mapping),
    ]
    
    results = {}
    
    for test_name, test_func in tests:
        try:
            results[test_name] = test_func()
        except Exception as e:
            print_error(f"Test {test_name} crashed: {str(e)}")
            results[test_name] = False
        
        time.sleep(0.5)  # Brief pause between tests
    
    # Print summary
    print(f"\n{Colors.BOLD}{Colors.BLUE}")
    print("=" * 80)
    print("TEST SUMMARY")
    print("=" * 80)
    print(f"{Colors.ENDC}")
    
    passed = 0
    total = len(results)
    
    for test_name, result in results.items():
        if result:
            print_success(f"{test_name}: PASSED")
            passed += 1
        else:
            print_error(f"{test_name}: FAILED")
    
    print(f"\n{Colors.BOLD}Results: {passed}/{total} tests passed{Colors.ENDC}")
    
    if passed == total:
        print_success("All tests passed! ✨")
        return True
    else:
        print_error(f"{total - passed} tests failed!")
        return False

if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)