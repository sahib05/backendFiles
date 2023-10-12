import requests
from pprint import pprint

BASE_URL = "http://randomuser0808.pythonanywhere.com/"  # Update with the correct base URL

def test_email():
    email = "arnavch04@gmail.com"  # Update with a valid shift ID

    endpoint = f"{BASE_URL}/check_email/{email}"
    response = requests.get(endpoint)

    print("Response status code:NFOR EMAIL", response.status_code)
    print("Response JSON:")
    pprint(response.json())

test_email()

def test_get_free_employees_for_shift_route():
    shift_id = "18PQX65JJ1DX4"  # Update with a valid shift ID

    endpoint = f"{BASE_URL}/get_free_employees_for_shift/{shift_id}"
    response = requests.get(endpoint)

    print("Response status code:", response.status_code)
    print("Response JSON:")
    pprint(response.json())


test_get_free_employees_for_shift_route()

def test_get_free_employees_for_shift_route():
    shift_id = "18PQX65JJ1DX4"  # Update with a valid shift ID

    endpoint = f"{BASE_URL}/get_free_employees_for_shift/{shift_id}"
    response = requests.get(endpoint)

    print("Response status code:", response.status_code)
    print("Response JSON:")
    pprint(response.json())


test_get_free_employees_for_shift_route()

def test_update_shifts_for_day_and_employee_route():
    day = "2023-10-03"  # Update with a valid date
    employee_id = "TMp1dO6LFjcRwFkG"  # Update with a valid employee ID

    # Sample shift data
    shifts = [
        {
            "start_at": "2023-10-03T10:00:00Z",
            "end_at": "2023-10-03T14:00:00Z",
            # ... other shift data fields
        },
        {
            "start_at": "2023-10-03T15:00:00Z",
            "end_at": "2023-10-03T19:00:00Z",
            # ... other shift data fields
        }
    ]

    payload = {
        "day": day,
        "employee_id": employee_id,
        "shifts": shifts
    }

    endpoint = f"{BASE_URL}/update_shifts_for_day_and_employee"
    response = requests.post(endpoint, json=payload)

    print("Response status code:", response.status_code)
    print("Response JSON:")
    pprint(response.json())


test_update_shifts_for_day_and_employee_route()

def test_get_shifts_by_day_and_employee_route():
    day = "2023-10-03"  # Update with a valid date
    employee_id = "TMp1dO6LFjcRwFkG"  # Update with a valid employee ID

    params = {
        "day": day,
        "employee_id": employee_id
    }

    endpoint = f"{BASE_URL}/get_shifts_by_day_and_employee"
    response = requests.get(endpoint, params=params)

    print("Response status code:", response.status_code)
    print("Response JSON:")
    pprint(response.json())


test_get_shifts_by_day_and_employee_route()

