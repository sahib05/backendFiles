import json
import sqlite3
from typing import Optional, List, Dict, Any
from flask import Flask, request, jsonify
import json
from datetime import datetime
import requests
from square.client import Client
from pprint import pprint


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

    def insertShift(self, shift):
        insert_data = (
            shift['id'],
            shift['employee_id'],
            shift['location_id'],
            shift['timezone'],
            shift['start_at'],
            shift['end_at'],
            shift['wage']['hourly_rate']['amount'],
            shift['wage']['hourly_rate']['currency'],
            shift['wage'].get('title', None),
            shift['wage'].get('job_id', None),
            shift['status'],
            shift['version'],
            shift['created_at'],
            shift['updated_at'],
            shift['team_member_id']
        )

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

    def checkAvailability(self):
        result = client.labor.list_team_member_wages()

        if result.is_success():
            print(result.body)
        elif result.is_error():
            print(result.errors)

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


@app.route('/insert_shift', methods=['POST'])
def insert_shift():
    shift_data = request.get_json()
    try:
        if not manager.check_shift_overlap(shift_data['employee_id'], shift_data['start_at'], shift_data['end_at']):
            if manager.isTimeValid(shift_data['start_at'], shift_data['end_at']):
                manager.insertShift(shift_data)
                return jsonify(message="Shift inserted successfully"), 201
            else:
                return jsonify(message="Start Time cannot be after End Time"), 400
        else:
            return jsonify(message="Shift Overlap"), 400
    except Exception as e:
        print(e)
        return jsonify(message = "There is an internal Server Error"), 500


@app.route('/get_shift/<shift_id>', methods=['GET'])
def get_shift(shift_id):
    shift = manager.getShift(shift_id)
    if shift:
        return jsonify(shift), 200
    else:
        return jsonify(message="Shift not found"), 404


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
