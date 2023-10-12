const BASE_URL = 'http://randomuser0808.pythonanywhere.com';

shiftId1 = 'GEXH5MV7C7QK1'
shiftId2 = '18PQX65JJ1DX4'
sample_json = {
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

async function createTable() {
  const response = await fetch(`${BASE_URL}/create_table`, {
    method: 'POST'
  });
  const data = await response.json();
  console.log(data);
}

async function insertShift(shiftData) {
  const response = await fetch(`${BASE_URL}/insert_shift`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json'
    },
    body: JSON.stringify(shiftData)
  });
 
  const data = await response.json;
  console.log(data);
}

async function getShift(shiftId) {
  const response = await fetch(`${BASE_URL}/get_shift/${shiftId}`);
  const data = await response.json();
  console.log(data);
}

async function updateShift(shiftId, updatedShiftData) {
  const response = await fetch(`${BASE_URL}/update_shift/${shiftId}`, {
    method: 'PUT',
    headers: {
      'Content-Type': 'application/json'
    },
    body: JSON.stringify(updatedShiftData)
  });
  const data = await response.json();
  console.log(data);
}

async function getAllShifts() {
  const response = await fetch(`${BASE_URL}/get_all_shifts`);
  const data = await response.json();
  console.log("All Shifts:",data);
}

async function searchShifts(criteria) {
  const queryParams = new URLSearchParams(criteria);
  const response = await fetch(`${BASE_URL}/search_shifts?${queryParams.toString()}`);
  const data = await response.json();
  console.log(data);
}

async function getShiftsByTimeRange(start_time, end_time) {
  const response = await fetch(`${BASE_URL}/get_shifts_by_time_range?start_time=${start_time}&end_time=${end_time}`);
  const data = await response.json();
  console.log(data);
}

async function deleteAllShifts() {
  const response = await fetch(`${BASE_URL}/delete_all_shifts`, {
    method: 'DELETE'
  });
  const data = await response.json();
  console.log(data);
}
search_criteria = {
    'employee_id': 'TMp1dO6LFjcRwFkG',
    'status': 'CLOSED'
}
async function testingApi(){
    await createTable()
    await deleteAllShifts()
    await getAllShifts()
    console.log(sample_json.shifts[0]);
    insertShift(sample_json.shifts[0])
    insertShift(sample_json.shifts[1])
    await getAllShifts()
    await getShift(shiftId1)
    getShift(shiftId2)
    await searchShifts(search_criteria)
    await getShiftsByTimeRange('2023-10-03T08:00:00Z','2023-10-03T18:00:00Z')
}

testingApi();


