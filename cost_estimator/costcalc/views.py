import json
from pathlib import Path
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET

# Load data once
BASE_DIR = Path(__file__).resolve().parent
with open(BASE_DIR / 'usa_col.json') as f:
    raw_data = json.load(f)

@csrf_exempt
def calculate_cost(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'POST request required'}, status=400)

    data = json.loads(request.body)
    city = data.get('city')
    if not city:
        return JsonResponse({'error': 'City is required'}, status=400)

    filtered = [item for item in raw_data if item['city'] == city]

    def price(name, default=0.0):
        for item in filtered:
            if item['item'] == name and item['price']:
                try:
                    return float(item['price'])
                except ValueError:
                    return default
        return default

    # === Accommodation ===
    acc_type = data.get('accommodation_type')
    location = data.get('location')

    if acc_type == 'Own apartment':
        rent = price('Apartment (1 bedroom) in City Centre', 1000) if location == 'City Center' \
            else price('Apartment (1 bedroom) Outside of Centre', 800)
    elif acc_type == 'Share house':
        rent = price('Apartment (3 bedrooms) in City Centre', 2400) / 3 if location == 'City Center' \
            else price('Apartment (3 bedrooms) Outside of Centre', 1800) / 3
    else:
        rent = 900  # Default average

    # === Meals out
    meals = data.get('meals_out', {})
    eating_out = (
        meals.get('breakfast', 0) * price("Cappuccino (regular)", 4) +
        meals.get('lunch', 0) * price("Meal, Inexpensive Restaurant", 15) +
        meals.get('dinner', 0) * (price("Meal for 2 People, Mid-range Restaurant, Three-course", 50) / 2)
    ) * 4

    # === Food at home
    food_budget_map = {"$": 100, "$$": 200, "$$$": 300}
    food_home = food_budget_map.get(data.get("food_budget", "$$"), 200)

    # === Utilities, Internet
    utilities = price("Basic (Electricity, Heating, Cooling, Water, Garbage) for 85m2 Apartment", 150)
    internet = price("Internet (60 Mbps or More, Unlimited Data, Cable/ADSL)", 60)

    # === Phone Plan
    phone_budget_map = {"$": 20, "$$": 50, "$$$": 80}
    mobile = phone_budget_map.get(data.get("phone_plan_budget", "$$"), 50)

    # === Transport
    transport_map = {
        "Never": 0,
        "Rarely": 10,
        "Sometimes": 30,
        "Often": 60,
        "Everyday": price("Monthly Pass (Regular Price)", 70)
    }
    transport = transport_map.get(data.get("transport_frequency", "Never"), 30)

    # === Social
    social_map = {
        "Never": 0,
        "Once a Month": 20,
        "Occasionally": 50,
        "Every Week": 100,
        "More than once a week": 150
    }
    social = social_map.get(data.get("social_frequency", "Never"), 50)

    # === Exercise
    exercise_type = data.get("exercise_type")
    if exercise_type == "Gym":
        exercise = price("Fitness Club, Monthly Fee for 1 Adult", 40)
    elif exercise_type == "Team sports":
        exercise = 30
    else:
        exercise = 0

    # === Clothing
    clothing_budget_map = {"$": 20, "$$": 40, "$$$": 80}
    clothing_items = data.get("clothing_items", 0)
    clothing_per_item = clothing_budget_map.get(data.get("clothing_budget", "$$"), 40)
    clothing = clothing_items * clothing_per_item

    # === Total
    total = sum([
        rent, utilities, internet, mobile, transport,
        food_home, eating_out, social, exercise, clothing
    ])

    return JsonResponse({
        "city": city,
        "monthly_costs": {
            "rent": round(rent, 2),
            "utilities": round(utilities, 2),
            "internet": round(internet, 2),
            "mobile": round(mobile, 2),
            "transport": round(transport, 2),
            "food_home": round(food_home, 2),
            "eating_out": round(eating_out, 2),
            "social": round(social, 2),
            "exercise": round(exercise, 2),
            "clothing": round(clothing, 2)
        },
        "total_monthly_cost": round(total, 2)
    })

@require_GET
def list_cities(request):
    cities = sorted(set(item["city"] for item in raw_data if item.get("city")))
    return JsonResponse({"cities": cities})
