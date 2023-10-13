import json
import sqlite3
from typing import Optional, List, Dict, Any
from flask import Flask, request, jsonify
import json
from datetime import datetime
import requests
from square.client import Client
from pprint import pprint
from datetime import datetime
from pytz import timezone
import random
import string

client = Client(
    access_token='EAAAEJGftLrMjJpHObZnrwTpl-1ng5X-83a706OcepyWz1qOUh9-hxZQ4SX073Cg',
    environment='sandbox'
)


class squareManager:
    def __init__(self):
        pass

    @staticmethod
    def createShift(employeeId, shiftData):
        employeeInfo = squareManager.getEmployeeInfo(employeeId)
        wageInfo = squareManager.getWageInfo(employeeId)

        shift_data = (
            squareManager.generate_unique_id(),
            employeeId,
            employeeInfo['location_ids'][0] if 'location_ids' in employeeInfo else "L51MDNKKBD38E",
            "America/New_York",
            shiftData['start_at'],
            shiftData['end_at'],
            wageInfo.get('wage_setting', {}).get('job_assignments', [{}])[
                0].get('hourly_rate', {}).get('amount', None),
            wageInfo.get('wage_setting', {}).get('job_assignments', [{}])[
                0].get('hourly_rate', {}).get('currency', None),
            wageInfo.get('wage_setting', {}).get(
                'job_assignments', [{}])[0].get('job_title', None),
            None,
            employeeInfo.get('status', None),
            1,
            squareManager.get_current_timestamp(),
            squareManager.get_current_timestamp(),
            employeeId,
        )

        return shift_data

    @staticmethod
    def getEmployeeInfo(employeeId: str):
        result = client.team.retrieve_wage_setting(
            team_member_id=employeeId
        )

        if result.is_success():
            return result.body

    @staticmethod
    def getWageInfo(employeeId: str):
        result = client.team.retrieve_wage_setting(
            team_member_id=employeeId
        )

        if result.is_success():
            return result.body

    @staticmethod
    def get_current_timestamp():
        # Get the current time in UTC
        current_time_utc = datetime.utcnow()

        # Convert to the desired timezone (e.g., Eastern Time)
        eastern = timezone('US/Eastern')
        current_time_eastern = current_time_utc.astimezone(eastern)

        # Format the timestamp in the desired format
        timestamp_format = "%Y-%m-%dT%H:%M:%S%z"
        formatted_timestamp = current_time_eastern.strftime(timestamp_format)

        return formatted_timestamp

    @staticmethod
    def generate_unique_id(length: Optional[int] = 12):
        characters = string.ascii_uppercase + string.digits
        unique_id = ''.join(random.choice(characters) for _ in range(length))
        return unique_id

    @staticmethod
    def checkEmail(email: str):
        result = client.team.search_team_members(
            body={}
        )

        if result.is_success():
            teamBody = result.body
            for teamMember in teamBody['team_members']:
                if teamMember['email_address'] == email:
                    return teamMember
            return False

class InventoryManagement:
    def __init__(self):
        pass

    @staticmethod
    def listCatalog():
        itemIds = []
        result = client.catalog.list_catalog()
        if result.is_success():
            print(result.body)
            for i in result.body["objects"]:
                pprint(i)
                print('=======================================')
                try: 
                    pprint(i['item_data']['variations'][0]['id'])
                    itemIds.append(i['item_data']['variations'][0]['id'])
                except Exception as e: 
                    print(e)
        elif result.is_error():
            print(result.errors)
        return itemIds
    
    @staticmethod
    def getItemInventory(itemId):
        result = client.inventory.retrieve_inventory_count(
            catalog_object_id = itemId,
            location_ids = "L51MDNKKBD38E"
        )
        if result.is_success():
            print(result.body)
            return result.body
        elif result.is_error():
            print(result.errors)

class scheduleManager:

    def __init__(self, tableName: Optional[str] = "shifts"):
        self.connection = sqlite3.connect('db.sqlite', check_same_thread=False)
        self.cursor = self.connection.cursor()
        self.tableName = tableName

    def createTable(self):
        tableColumns = [
            ["id", "VARCHAR(12) PRIMARY KEY"],
            ["employee_id", "VARCHAR(12)"],
            ["location_id", "VARCHAR(12)"],
            ["timezone", "VARCHAR(10)"],
            ["start_at", "TIMESTAMP"],
            ["end_at", "TIMESTAMP"],
            ["hourly_rate_amount", "DECIMAL(10, 2)"],
            ["hourly_rate_currency", "VARCHAR(3)"],
            ["job_title", "VARCHAR(255)"],
            ["job_id", "VARCHAR(12)"],
            ["status", "VARCHAR(10)"],
            ["version", "INT"],
            ["created_at", "TIMESTAMP"],
            ["updated_at", "TIMESTAMP"],
            ["team_member_id", "VARCHAR(12)"]
        ]
        tableColumnsSchema = ", ".join(
            [f"{i[0]} {i[1]}" for i in tableColumns])
        self.cursor.execute(
            f'CREATE TABLE IF NOT EXISTS {self.tableName} ({tableColumnsSchema})')
        self.connection.commit()

    def createRequestsTable(self):
        tableColumns = [
            ["id", "VARCHAR(12) PRIMARY KEY"],
            ["employee_id", "VARCHAR(12)"],
            ["location_id", "VARCHAR(12)"],
            ["timezone", "VARCHAR(10)"],
            ["start_at", "TIMESTAMP"],
            ["end_at", "TIMESTAMP"],
            ["hourly_rate_amount", "DECIMAL(10, 2)"],
            ["hourly_rate_currency", "VARCHAR(3)"],
            ["job_title", "VARCHAR(255)"],
            ["job_id", "VARCHAR(12)"],
            ["status", "VARCHAR(10)"],
            ["version", "INT"],
            ["created_at", "TIMESTAMP"],
            ["updated_at", "TIMESTAMP"],
            ["team_member_id", "VARCHAR(12)"],
            ["request_status","TEXT"]
        ]
        tableColumnsSchema = ", ".join(
            [f"{i[0]} {i[1]}" for i in tableColumns])
        self.cursor.execute(
            f'CREATE TABLE IF NOT EXISTS Requests ({tableColumnsSchema})')
        self.connection.commit()
    
    def insertRequestShift(self, employeeId, shiftData):
        temp_data = squareManager.createShift(employeeId, shiftData)
        toAdd = ("PENDING")
        insert_data = (*temp_data,"PENDING")
        self.cursor.execute("""
            INSERT INTO Requests VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, insert_data)
        self.connection.commit()
        return insert_data
    
    def getAllRequests(self):
        self.cursor.execute("SELECT * FROM Requests")
        shifts = self.cursor.fetchall()

        columns = [i[0] for i in self.cursor.description]
        return [dict(zip(columns, shift)) for shift in shifts]
    
    def updateRequestStatus(self, shiftId, newStatus):
        self.cursor.execute("""Update Requests set request_status = ? where id = ?""", (newStatus, shiftId))
        self.connection.commit()

    def get_all_requests(self) -> List[Dict[str, Any]]:
        self.cursor.execute("SELECT * FROM Requests")
        shifts = self.cursor.fetchall()

        columns = [i[0] for i in self.cursor.description]
        return [dict(zip(columns, shift)) for shift in shifts]
        
    def insertShift(self, employeeId, shiftData):
        insert_data = squareManager.createShift(employeeId, shiftData)

        self.cursor.execute("""
            INSERT INTO shifts VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, insert_data)

        self.connection.commit()

    def getShift(self, shiftId: str) -> Optional[Dict[str, Any]]:
        self.cursor.execute("SELECT * FROM shifts WHERE id=?", (shiftId,))
        shift = self.cursor.fetchone()
        if shift:
            columns = [i[0] for i in self.cursor.description]
            return dict(zip(columns, shift))
        return None

    def searchShifts(self, criteria: Dict[str, Any]) -> List[Dict[str, Any]]:
        query = "SELECT * FROM shifts WHERE "
        conditions = []
        values = []

        for key, value in criteria.items():
            conditions.append(f"{key}=?")
            values.append(value)

        query += " AND ".join(conditions)
        self.cursor.execute(query, tuple(values))
        shifts = self.cursor.fetchall()

        columns = [i[0] for i in self.cursor.description]
        return [dict(zip(columns, shift)) for shift in shifts]

    def deleteShift(self, shiftId: str) -> Optional[str]:
        """Delete a shift with the given ID."""
        try:
            self.cursor.execute("DELETE FROM shifts WHERE id=?", (shiftId,))
            self.connection.commit()
            return "Shift deleted successfully."
        except sqlite3.Error as e:
            print("An error occurred while deleting the shift:", str(e))
            return None

    def updateShift(self, shift_id: str, updated_shift_data: Dict[str, Any]):
        """Update a shift with the given ID."""

        update_data = (

            updated_shift_data.get('employee_id'),
            updated_shift_data.get('location_id'),
            updated_shift_data.get('timezone'),
            updated_shift_data.get('start_at'),
            updated_shift_data.get('end_at'),
            updated_shift_data.get('wage', {}).get(
                'hourly_rate', {}).get('amount'),
            updated_shift_data.get('wage', {}).get(
                'hourly_rate', {}).get('currency'),
            updated_shift_data.get('wage', {}).get('title', None),
            updated_shift_data.get('wage', {}).get('job_id', None),
            updated_shift_data.get('status'),
            updated_shift_data.get('version'),
            updated_shift_data.get('created_at'),
            updated_shift_data.get('updated_at'),
            updated_shift_data.get('team_member_id'),
            shift_id
        )

        self.cursor.execute("""
            UPDATE shifts
            SET employee_id=?, location_id=?, timezone=?, start_at=?, end_at=?,
                hourly_rate_amount=?, hourly_rate_currency=?, job_title=?, job_id=?,
                status=?, version=?, created_at=?, updated_at=?, team_member_id=?
            WHERE id=?
        """, update_data)

        self.connection.commit()
        print("Shift updated.")

    @staticmethod
    def calculateTimeDifference(time_str1, time_str2) -> int:
        # Parse the time strings to datetime objects
        time1 = datetime.strptime(time_str1, '%Y-%m-%dT%H:%M:%SZ')
        time2 = datetime.strptime(time_str2, '%Y-%m-%dT%H:%M:%SZ')
        # Calculate the time difference in seconds
        time_diff = (time2 - time1).total_seconds()
        return time_diff

    @staticmethod
    def isTimeValid(time_str1, time_str2) -> bool:
        return (scheduleManager.calculateTimeDifference(time_str1, time_str2) > 0)

    @staticmethod
    def is_valid_time_format(time_str):
        try:
            datetime.strptime(time_str, '%Y-%m-%dT%H:%M:%SZ')
            return True
        except ValueError:
            return False

    def get_all_shifts(self) -> List[Dict[str, Any]]:
        self.cursor.execute("SELECT * FROM shifts")
        shifts = self.cursor.fetchall()

        columns = [i[0] for i in self.cursor.description]
        return [dict(zip(columns, shift)) for shift in shifts]

    def get_shifts_by_employee(self, employee_id: str) -> List[Dict[str, Any]]:
        criteria = {'employee_id': employee_id}
        return self.searchShifts(criteria)

    def get_shifts_by_day_and_employee(self, day: str, employee_id: str) -> List[Dict[str, Any]]:
        """
        Get all shifts for a given day and employee ID.

        Parameters:
        - day (str): The day in ISO 8601 format (e.g., "2023-10-03").
        - employee_id (str): The employee ID.

        Returns:
        - List[Dict[str, Any]]: A list of shift details for the specified day and employee.
        """
        start_time = f"{day}T00:00:00Z"
        end_time = f"{day}T23:59:59Z"

        query = """
            SELECT * FROM shifts
            WHERE employee_id = ? AND start_at >= ? AND end_at <= ?
        """
        self.cursor.execute(query, (employee_id, start_time, end_time))
        shifts = self.cursor.fetchall()

        columns = [i[0] for i in self.cursor.description]
        return [dict(zip(columns, shift)) for shift in shifts]

    def get_shifts_by_status(self, status: str) -> List[Dict[str, Any]]:
        criteria = {'status': status}
        return self.searchShifts(criteria)

    def get_shifts_by_time_range(self, start_time: str, end_time: str) -> List[Dict[str, Any]]:
        query = """
            SELECT * FROM shifts
            WHERE start_at >= ? AND end_at <= ?
        """
        self.cursor.execute(query, (start_time, end_time))
        shifts = self.cursor.fetchall()

        columns = [i[0] for i in self.cursor.description]
        return [dict(zip(columns, shift)) for shift in shifts]

    def check_shift_overlap(self, employee_id: str, new_start_time: str, new_end_time: str) -> bool:
        query = """
            SELECT * FROM shifts
            WHERE employee_id = ?
                AND ((start_at >= ? AND start_at < ?) OR (end_at > ? AND end_at <= ?))
        """
        self.cursor.execute(query, (employee_id, new_start_time,
                            new_end_time, new_start_time, new_end_time))
        overlapping_shifts = self.cursor.fetchall()

        return (len(overlapping_shifts) > 0)

    def check_shift_overlap_update(self, employee_id: str, new_start_time: str, new_end_time: str, shift_id: str) -> bool:
        query = """
            SELECT * FROM shifts
            WHERE employee_id = ?
                AND ((start_at >= ? AND start_at < ?) OR (end_at > ? AND end_at <= ?))
                AND shift_id != ?
        """
        self.cursor.execute(query, (employee_id, new_start_time,
                            new_end_time, new_start_time, new_end_time, shift_id))
        overlapping_shifts = self.cursor.fetchall()

        return (len(overlapping_shifts) > 0)

    def deleteAllShifts(self):
        self.cursor.execute(f"DELETE FROM {self.tableName}")
        self.connection.commit()
        print("All shifts deleted.")

    def listColumns(self):
        query = f"PRAGMA table_info({self.tableName})"
        self.cursor.execute(query)
        columns_info = self.cursor.fetchall()

        column_value_types = {}
        for column_info in columns_info:
            column_name = column_info[1]
            column_type = column_info[2]
            column_value_types[column_name] = column_type

        return column_value_types

    def update_shifts_for_day_and_employee(self, day: str, employeeId: str, shifts: List[Dict[str, Any]]) -> str:
        """
        Update shifts for a specific day and employee. Deletes previous shifts and saves the new shifts.

        Parameters:
        - day (str): The day in ISO 8601 format (e.g., "2023-10-03").
        - employee_id (str): The employee ID.
        - shifts (List[Dict[str, Any]]): List of shift details to be saved for the specified day and employee.

        Returns:
        - str: A message indicating the result of the update.
        """
        # Delete previous shifts for the specified day and employee
        self.cursor.execute("DELETE FROM shifts WHERE employee_id=? AND start_at >= ? AND end_at <= ?",
                            (employeeId, f"{day}T00:00:00Z", f"{day}T23:59:59Z"))
        self.connection.commit()

        # Insert the new shifts
        for shift in shifts:
            shift_data = squareManager.createShift(employeeId, shift)
            self.cursor.execute("""
                INSERT INTO shifts VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, shift_data)

        self.connection.commit()
        return "Shifts updated successfully."

    def get_free_employees_for_shift(self, shift_id: str) -> List[Dict[str, Any]]:
        """
        Get all employees who are free during the specified shift and order them by their availability.

        Parameters:
        - shift_id (str): The ID of the shift.

        Returns:
        - List[Dict[str, Any]]: A list of employee details who are free during the specified shift, ordered by availability.
        """
        # Get the details of the specified shift
        shift = self.getShift(shift_id)
        if not shift:
            return []

        start_time = shift['start_at']
        end_time = shift['end_at']

        # Get all employees who are free during the specified shift
        query = """
            SELECT employee_id, MAX(start_at) AS max_start_time, MIN(end_at) AS min_end_time
            FROM shifts
            WHERE (start_at >= ? AND start_at < ?) OR (end_at > ? AND end_at <= ?)
            GROUP BY employee_id
            ORDER BY (MIN(end_at) - MAX(start_at)) ASC
        """
        self.cursor.execute(
            query, (start_time, end_time, start_time, end_time))
        employees = self.cursor.fetchall()

        # Organize employee data
        employee_data = []
        for employee in employees:
            employee_id = employee[0]
            max_start_time = employee[1]
            min_end_time = employee[2]
            total_free_time = self.calculateTimeDifference(
                max_start_time, min_end_time)
            employee_data.append({
                'employee_id': employee_id,
                'total_free_time': total_free_time
            })

        # Sort employees by total free time (in ascending order)
        employee_data.sort(key=lambda x: x['total_free_time'])

        # Retrieve detailed information for each employee
        detailed_employees = []
        for employee_info in employee_data:
            employee_id = employee_info['employee_id']
            employee_details = self.getShift(employee_id)
            if employee_details:
                detailed_employees.append(employee_details)

        return detailed_employees

    def checkAvailability(self):
        result = client.labor.list_team_member_wages()

        if result.is_success():
            print(result.body)
        elif result.is_error():
            print(result.errors)

    def get_free_employees_for_shift_from_employeeId(self, employeeId: str, startTime, endTime) -> List[Dict[str, Any]]:

        """
        Get all employees who are free during the specified shift and order them by their availability.

        Parameters:
        - shift_id (str): The ID of the shift.

        Returns:
        - List[Dict[str, Any]]: A list of employee details who are free during the specified shift, ordered by availability.
        """
        # Get the details of the specified shift
        # shift = self.getShift(shift_id)
        # if not shift:
        #     return []

        # start_time = shift['start_at']
        # end_time = shift['end_at']
        # Get all employees who are free during the specified shift
        query = """
            SELECT employee_id, start_at, end_at
            FROM shifts
            WHERE start_at >= ? AND end_at <= ?
        """
        self.cursor.execute(
            query, (startTime, endTime))
        employees = self.cursor.fetchall()
        print("--------------------------------------")
        print("--------------------------------------")
        print("--------------------------------------")
        print("--------------------------------------")
        print(employees)
        employee_data = []
        for i in employees:
            employee_data.append({
                'employee_id': i[0],
                'start_at': i[1],
                'end_at': i[2]
            })
        return employee_data
        # Organize employee data
        # employee_data = []
        # for employee in employees:
        #     employee_id = employee[0]
        #     max_start_time = employee[1]
        #     min_end_time = employee[2]
        #     total_free_time = self.calculateTimeDifference(
        #         max_start_time, min_end_time)
        #     employee_data.append({
        #         'employee_id': employee_id,
        #         'total_free_time': total_free_time
        #     })

        # # Sort employees by total free time (in ascending order)
        # employee_data.sort(key=lambda x: x['total_free_time'])

        # # Retrieve detailed information for each employee
        # detailed_employees = []
        # for employee_info in employee_data:
        #     employee_id = employee_info['employee_id']
        #     employee_details = self.getShift(employee_id)
        #     if employee_details:
        #         detailed_employees.append(employee_details)

        # return detailed_employees

    def closeConnection(self):
        self.connection.close()


manager = scheduleManager()
manager.createTable()
print(manager.check_shift_overlap('TMp1dO6LFjcRwFkG',
      '2023-10-03T13:00:00Z', '2023-10-03T14:00:00Z'))
print(manager.calculateTimeDifference(
    '2023-10-03T14:00:00Z', '2023-10-03T13:00:00Z'))

app = Flask(__name__)


@app.route('/create_table', methods=['POST'])
def create_table():
    manager.createTable()
    return jsonify(message="Table created successfully"), 200

@app.route('/create_requests_table', methods=['POST'])
def create_requests_table():
    manager.createRequestsTable()
    return jsonify(message="Table created successfully"), 200


@app.route('/insert_shift', methods=['POST'])
def insert_shift():
    shift_data = request.get_json()
    employeeId = shift_data['employee_id']
    shifts = shift_data['shifts']
    for shift in shifts:
        if not manager.check_shift_overlap(shift_data['employee_id'], shift['start_at'], shift['end_at']):
            if manager.isTimeValid(shift['start_at'], shift['end_at']):
                manager.insertShift(employeeId,shift)
                return jsonify(message="Shift inserted successfully"), 201
            else:
                return jsonify(message="Start Time cannot be after End Time"), 400
        else:
            return jsonify(message="Shift Overlap"), 400

@app.route('/insert_requests_shift',methods = ['POST'])
def insert_requests_shift():
    shift_data = request.get_json()
    employee_id = shift_data['employee_id']
    shifts = shift_data['shifts']
    for shift in shifts:
        inserted = manager.insertRequestShift(employee_id, shift)
        return jsonify(message=inserted), 201
    return jsonify (message = "Some Error"), 500

@app.route('/update_requests_table/<shift_id>', methods = ['POST'])
def update_requests_shift(shift_id):
    shift_data = request.get_json()
    new_status = shift_data['new_status']
    manager.updateRequestStatus(shift_id, newStatus= new_status)
    return jsonify(message = "Updated the request status"), 200

@app.route('/get_all_requests', methods = ['GET'])
def get_all_requests():
    shifts = manager.get_all_requests()
    return jsonify(shifts), 200

@app.route('/get_shift/<shift_id>', methods=['GET'])
def get_shift(shift_id):
    shift = manager.getShift(shift_id)
    if shift:
        return jsonify(shift), 200
    else:
        return jsonify(message="Shift not found"), 404


@app.route('/get_shifts_by_day_and_employee', methods=['GET'])
def get_shifts_by_day_and_employee_route():
    day = request.args.get('day')
    employee_id = request.args.get('employee_id')

    # Ensure both day and employee_id are provided
    if not day or not employee_id:
        return jsonify(message="Both day and employee_id are required."), 400

    shifts = manager.get_shifts_by_day_and_employee(day, employee_id)
    return jsonify(shifts), 200


@app.route('/update_shift/<shift_id>', methods=['PUT'])
def update_shift(shift_id):
    updated_shift_data = request.get_json()
    if not manager.check_shift_overlap(updated_shift_data['employee_id'], updated_shift_data['start_at'], updated_shift_data['end_at'], updated_shift_data['shift_id']):
        if manager.isTimeValid(updated_shift_data['start_at'], updated_shift_data['end_at']):
            manager.updateShift(shift_id, updated_shift_data)
            return jsonify(message="Shift updated successfully"), 200
        else:
            return jsonify(message="Start Time cannot be after End Time"), 400
    else:
        return jsonify(message="Shift Overlap"), 400


@app.route('/get_all_shifts', methods=['GET'])
def get_all_shifts():
    shifts = manager.get_all_shifts()
    return jsonify(shifts), 200


@app.route('/search_shifts', methods=['GET'])
def search_shifts():
    criteria = request.args.to_dict()
    shifts = manager.searchShifts(criteria)
    return jsonify(shifts), 200


@app.route('/get_shifts_by_time_range', methods=['GET'])
def get_shifts_by_time_range():
    start_time = request.args.get('start_time')
    end_time = request.args.get('end_time')
    if manager.isTimeValid(start_time, end_time):
        shifts = manager.get_shifts_by_time_range(start_time, end_time)
        return jsonify(shifts), 200
    else:
        return jsonify("Start Time cannot be after End Time"), 400


@app.route('/delete_all_shifts', methods=['DELETE'])
def delete_all_shifts():
    manager.deleteAllShifts()
    return jsonify(message="All shifts deleted successfully"), 200


@app.route('/get_column_value_types', methods=['GET'])
def get_column_value_types():
    columns_info = manager.listColumns()
    return jsonify(columns_info), 200


@app.route('/delete_shift/<shift_id>', methods=['DELETE'])
def delete_shift(shift_id):
    result = manager.deleteShift(shift_id)
    if result:
        return jsonify(message=result), 200
    else:
        return jsonify(message="Failed to delete shift."), 500


@app.route('/update_shifts_for_day_and_employee', methods=['POST'])
def update_shifts_for_day_and_employee_route():
    shift_data = request.get_json()
    day = shift_data.get('day')
    employee_id = shift_data.get('employee_id')
    shifts = shift_data.get('shifts', [])

    # Ensure both day and employee_id are provided
    if not day or not employee_id:
        return jsonify(message="Both day and employee_id are required."), 400

    # Ensure shifts data is provided
    if not shifts:
        return jsonify(message="No shifts provided."), 400

    result = manager.update_shifts_for_day_and_employee(
        day, employee_id, shifts)
    return jsonify(message=result), 200


@app.route('/get_free_employees_for_shift/<shift_id>', methods=['GET'])
def get_free_employees_for_shift_route(shift_id):
    employees = manager.get_free_employees_for_shift(shift_id)
    return jsonify(employees), 200

@app.route('/get_free_employees_for_shift_by_employee/', methods=['POST'])
def get_free_employees_for_shift_route_by_employee():
    shift_data = request.get_json()
    employeeId = shift_data.get('employee_id')
    startTime = shift_data.get('start_at')
    endTime = shift_data.get('end_at')
    try: 
        employees = manager.get_free_employees_for_shift_from_employeeId(employeeId,startTime, endTime)
        return jsonify(employees), 200
    except Exception as e: 
        print(e)
        return jsonify(error = e),500
        

@app.route('/check_email/<email_address>', methods=['GET'])
def check_email_route(email_address):
    try:
        return jsonify(emailExists=squareManager.checkEmail(email_address)), 200
    except Exception as e:
        return jsonify(message="Internal Server Error"), 400

@app.route('/get_inventory',methods = ['GET'])
def getInventory():
    try: 
        items = InventoryManagement.listCatalog()
        itemsInventory = []
        for i in items: 
            x = InventoryManagement.getItemInventory(i)
            print("X:",x)
            itemsInventory.append(x)
            
        return jsonify(inventory = itemsInventory), 200
    except Exception as e: 
        return jsonify(error = e), 400

if __name__ == '__main__':
    app.run(debug=True)

# Provided JSON data (completed)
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
# Create a schedule manager instance and set up the table
