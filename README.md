Task Manager with Roles API

Project Overview:
Developed a role-based Task Manager API using FastAPI and MongoDB that enables admins to assign tasks to employees, while employees can track progress and update task status. The system incorporates JWT authentication, role-based access control, and background email notifications for task assignments, providing a production-ready backend solution for enterprise task management.

Key Features:

JWT Authentication: Secure login and registration for admins and employees

Role-Based Access Control:

Admin: Create, assign, delete, and monitor tasks

Employee: View assigned tasks and update progress

CRUD Operations: Manage tasks efficiently

Task Assignment & Progress Tracking: Employees can mark tasks as Pending, In Progress, or Completed

Background Email Notifications: Automatic email alerts on task assignment

Filtering & Sorting: Filter tasks by status, priority, or due date

MongoDB Integration: Efficient storage with indexing for fast queries

Technical Stack:

Backend: FastAPI (Python)

Database: MongoDB (NoSQL)

Authentication: JWT Tokens

Email Notifications: FastAPI BackgroundTasks with SMTP (or third-party services)

Libraries: pydantic, python-jose, bcrypt, motor

Learning Outcomes / Skills Demonstrated:

Implementing role-based security in FastAPI

Managing multi-user CRUD operations with ownership rules

Sending asynchronous background notifications

Designing scalable MongoDB data models for tasks and users

Applying filters, sorting, and indexes for optimized queries

Building production-ready backend systems with clean folder structure

Real-World Applications:

Enterprise task management systems (like Asana, Trello, ClickUp)

Internal employee tracking dashboards

Automated assignment & notification systems
