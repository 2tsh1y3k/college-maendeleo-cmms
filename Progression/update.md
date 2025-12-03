# Cahier de Bord - College Maendeleo Management System (CMMS)

---

## 1. Project Context

**Purpose:**
The College Maendeleo Management System (CMMS) is the digital backbone of the school, designed to eliminate administrative friction and create a cohesive educational ecosystem. It moves beyond simple record-keeping to become an intelligent platform that empowers staff with data-driven insights, fosters transparent and proactive communication with parents, and ensures complete financial and operational auditability. The ultimate goal is to enhance the educational experience for students by allowing educators and administrators to focus less on paperwork and more on teaching and mentorship.

The CMMS is designed to be the **centralized platform for managing all school operations**, from student data to finances, health, discipline, and communications. Its goal is to **streamline administration, enhance parent-school communication, provide auditable records, and deliver a professional, modern, and addictive user experience**. CMMS supports multiple school sections (Maternelle, Primaire, Technical) and provides role-based dashboards for efficient management.

**Scope:**

* Full management of student personal, parental, and health data
* Academic tracking: grades, history, admission tests, transcripts
* Document management (PDFs, bulletins, dossiers)
* Fee and finance management with audit trails
* Communication platform for parents and staff
* Multi-user system with role-based access
* Web, Android, and desktop platforms
* Student Lifecycle Management: A single, secure source of truth for every student from admission to alumni

**Target Users:**

* School administration
* Teachers
* Finance personnel
* Parents and guardians
* Students (via parent access)

**High-level Goals & Constraints:**

* Full auditability and traceability of actions
* Multi-section support and flexible semester/trimester structures
* Bank-like financial system for fee management
* Extendable for future modules without restructuring
* Secure, French-language interface with English code

---

## 2. Assumptions

* Three school sections managed (Maternelle, Primaire, Technical)
* Academic reporting supports semesters and trimesters
* Auditable and traceable system for finances and actions
* Multi-platform (web, Android, desktop) support
* Each student has at least one parent/guardian responsible for fees
* Multiple phone numbers per parent/guardian
* Document storage in PDF format for bulletins, dossiers, health records
* Platform improves communication between parents and school
* Future-proof modular architecture
* User actions logged for accountability

---

## 3. Database Schema

| Model           | Description                  | Relations                                                   | Notes / Why                                                             |
| --------------- | ---------------------------- | ----------------------------------------------------------- | ----------------------------------------------------------------------- |
| Student         | Personal & academic info     | One-to-many: Parent, Health, SchoolHistory, StudentDocument | Core model; stores essential student info; allows expansion             |
| Parent          | Parent info (father/mother)  | Related to Student                                          | Optional fields; supports separated parents                             |
| Guardian        | Responsible for fees         | Related to Student                                          | Can be parent or other guardian; stores contact, profession             |
| SchoolHistory   | Academic history per student | Related to Student                                          | Multiple years and schools; stores percentage, conduct, bulletin        |
| StudentDocument | School documents             | Related to Student                                          | PDFs linked to year/class; avoids clutter in Student table              |
| Health          | Physical and medical info    | Related to Student                                          | Stores vision, hearing, mobility, allergies; separate table for clarity |
| AdmissionTest   | Admission evaluation         | Related to Student                                          | Determines class/option; stores evaluation results                      |
| Assignment      | Homework/classwork           | Embedded in Evaluations                                     | Supports continuous assessment; submissions and teacher feedback        |

---

## 4. App Inventory & Phases

### Phase 1 – Core Academic Foundation (MVP)

* Core
* User
* Student
* Enrollment
* Courses
* Schedule/Timetable
* Evaluations (with Assignments)
* Attendance
* Finance
* Teacher
* Messaging
* Discipline
* Library

### Phase 2 – School Life & Services

* Canteen
* Clubs & Activities
* Events

### Phase 3 – Communication & Collaboration

* Notifications
* Portal
* API

### Phase 4 – Advanced Features & Analytics

* Analytics
* Reports
* Inventory
* HR
* Alumni

### Phase 5 – Future Expansion & Integration

* E-Learning
* Transport
* Partnerships
* Marketplace

---

## 5. Progression / Development Log

| Date       | Feature / Change | Description                                | Decision & Reasoning                       | Notes                          |                               |
| ---------- | ---------------- | ------------------------------------------ | ------------------------------------------ | ------------------------------ | ----------------------------- |
| 2025-08-07 | Student model    | Personal info, photo, transportation       | Core model; supports ID cards and security | -                              |                               |
| 2025-08-07 | Parent fields    | Father/mother info, multiple phone numbers | Optional; supports separate parents        | Flexible design                |                               |
| 2025-08-07 | Guardian model   | Fee-responsible person                     | Can be parent or other; full contact info  | Prevents confusion on fees     |                               |
| 2025-08-07 | SchoolHistory    | Academic history                           | Separate table for multiple years          | Flexible reporting             |                               |
| 2025-08-07 | StudentDocument  | PDFs storage                               | Linked to student, year, class             | Keeps documents organized      |                               |
| 2025-08-07 | Health           | Medical info                               | Separate table                             | Allows future expansion        |                               |
| 2025-08-07 | AdmissionTest    | Evaluation results                         | Determines placement                       | Supports admission workflow    |                               |
| 2025-08-07 | Assignment       | Homework/classwork                         | Embedded in Evaluations                    | Supports continuous assessment | Flexible for future expansion |

---

## 6. User Roles and Permissions

*Remains unchanged from previous version*

---

## 7. Fees, Taxes, and Payments

*Remains unchanged from previous version*

---

## 8. Dashboards

*Remains unchanged from previous version*

---

## 9. System Architecture & Tools

*Remains unchanged from previous version*

---

## 10. UI/UX – Multi-Platform Modern Experience

*Remains unchanged from previous version*

---

## 11. Desired Results / Future Considerations

*Remains unchanged from previous version*

---

## 12. References

*Remains unchanged from previous version*
