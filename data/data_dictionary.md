# Data Dictionary: student_grades_raw.csv

This document describes the columns in the raw student grades dataset.

| Column Name     | Type    | Description                                                                 |
|-----------------|---------|-----------------------------------------------------------------------------|
| `student_id`    | String  | A unique identifier for each student.                                       |
| `assignment`    | String  | The name of the assignment (e.g., Homework1, Midterm).                      |
| `score`         | Integer | The score the student received on the assignment. Can be empty.             |
| `max_score`     | Integer | The maximum possible score for the assignment.                              |
| `date_submitted`| Date    | The date the student submitted the assignment (YYYY-MM-DD).                 |
| `due_date`      | Date    | The due date for the assignment (YYYY-MM-DD).                               |
| `submission_type`| String | The status of the submission (e.g., 'ontime', 'late', 'missing', 'makeup'). |
| `notes`         | String  | Additional context or notes about the submission (e.g., '1 day late').      |