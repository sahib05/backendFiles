import requests
import pandas
import json
import sysconfig
print(sysconfig.get_paths()["purelib"])

# Sample JSON data
sample_json = {
    "employee_id": 'TMniveyDhkFkSHSV',
    "shifts": [
        {
            "id": "GEXH5MV7C7QK1",
            "employee_id": "TMniveyDhkFkSHSV",
            "location_id": "L51MDNKKBD38E",
            "timezone": "UTC",
            "start_at": "2023-10-03T08:00:00Z",
            "end_at": "2023-10-03T19:00:00Z",
            "wage": {
                "hourly_rate": {
                    "amount": 0,
                    "currency": "USD"
                }
            },
            "status": "CLOSED",
            "version": 1,
            "created_at": "2023-10-04T05:48:09Z",
            "updated_at": "2023-10-04T05:48:09Z",
            "team_member_id": "TMniveyDhkFkSHSV"
        },
        {
            "id": "18PQX65JJ1DX4",
            "employee_id": "TMp1dO6LFjcRwFkG",
            "location_id": "L51MDNKKBD38E",
            "timezone": "UTC",
            "start_at": "2023-10-03T09:00:00Z",
            "end_at": "2023-10-03T13:00:00Z",
            "wage": {
                "title": "Full Stack Developer",
                "hourly_rate": {
                    "amount": 2500,
                    "currency": "USD"
                },
                "job_id": "62n2LDxzkdQZFhy8iRQf57b2"
            },
            "status": "CLOSED",
            "version": 1,
            "created_at": "2023-10-04T05:37:58Z",
            "updated_at": "2023-10-04T05:37:58Z",
            "team_member_id": "TMp1dO6LFjcRwFkG"
        }
    ]
}

new_json = {
    "employee_id" : "TMniveyDhkFkSHSV", 
    "shifts" : [
        {
            "start_at": "2023-10-03T08:00:00Z",
            "end_at": "2023-10-03T19:00:00Z",
        }, 
        {
            "start_at": "2023-10-02T08:00:00Z",
            "end_at": "2023-10-02T19:00:00Z",
        }
    ]
}
BASE_URL = 'http://randomuser0808.pythonanywhere.com'
BASE_URL = 'http://127.0.0.1:5000'
shift_id = 'PZIQYILHMAJ8'
response = requests.post(f'{BASE_URL}/create_requests_table')
response = requests.post(f'{BASE_URL}/insert_requests_shift', json = new_json)
print('Response:', response.json())
response = requests.get(f'{BASE_URL}/get_all_requests')
print(response.json())
response = requests.post(f'{BASE_URL}/update_requests_table/{shift_id}', json = {"new_status" : "APPROVED"})
# response = requests.get(f'{BASE_URL}/get_inventory')
# print(response.json())
# print("here")

# # # Create the table and delete all shifts
# # requests.post(f'{BASE_URL}/create_table')
# # requests.delete(f'{BASE_URL}/delete_all_shifts')


# # Insert shifts
# # for shift_data in sample_json['shifts']:
# # requests.post(f'{BASE_URL}/insert_shift', json=sample_json)

# print("\nALL SHIFTS:")
# response = requests.get(f'{BASE_URL}/get_all_shifts')
# print(response.json())

# result = requests.post(f'{BASE_URL}/get_free_employees_for_shift_by_employee/', json={"employee_id": "TMniveyDhkFkSHSV",  "start_at": "2023-10-03T07:00:00",
#                                                                                       "end_at": "2023-10-03T19:00:00Z"})
# print(" again")
# print(result.json())
# # Test getShift function
# print("Testing getShift:")
# print("Get shift with id 'GEXH5MV7C7QK1':")
# response = requests.get(f'{BASE_URL}/get_shift/GEXH5MV7C7QK1')
# print(response.json())

# print("Get shift with id '18PQX65JJ1DX4':")
# response = requests.get(f'{BASE_URL}/get_shift/18PQX65JJ1DX4')
# print(response.json())

# # Test searchShifts function
# print("\nTesting searchShifts:")
# search_criteria = {
#     'employee_id': 'TMp1dO6LFjcRwFkG',
#     'status': 'CLOSED'
# }
# response = requests.get(f'{BASE_URL}/search_shifts', params=search_criteria)
# print(response.json())

# print("\nALL SHIFTS:")
# response = requests.get(f'{BASE_URL}/get_all_shifts')
# print(response.json())

# # Test listColumns function
# print("\nColumn Value Types:")
# response = requests.get(f'{BASE_URL}/get_column_value_types')
# print(response.json())

# # Test get_shifts_by_time_range function
# print("\nTIME SHIFT:")
# print("\nShifts within the time range '2023-10-03T08:00:00Z' to '2023-10-03T18:00:00Z':")
# time_range_shifts = requests.get(f'{BASE_URL}/get_shifts_by_time_range', params={
#     'start_time': '2023-10-03T08:00:00Z',
#     'end_time': '2023-10-03T18:00:00Z'
# })
# print(time_range_shifts.json())
