# Cahier de Bord - College Maendeleo Management System (CMMS)

---

## 1. Project Context
**Purpose:**  
The College Maendeleo Management System (CMMS) is the digital backbone of the school, designed to eliminate administrative friction and create a cohesive educational ecosystem. It moves beyond simple record-keeping to become an intelligent platform that empowers staff with data-driven insights, fosters transparent and proactive communication with parents, and ensures complete financial and operational auditability. The ultimate goal is to enhance the educational experience for students by allowing educators and administrators to focus less on paperwork and more on teaching and mentorship.

The CMMS is designed to be the **centralized platform for managing all school operations**, from student data to finances, health, discipline, and communications. Its goal is to **streamline administration, enhance parent-school communication, provide auditable records, and deliver a professional, modern, and addictive user experience**. CMMS supports multiple school sections (Maternelle, Primaire, Technical) and provides role-based dashboards for efficient management.

**Scope:**  
- Full management of student personal, parental, and health data  
- Academic tracking: grades, history, admission tests, transcripts  
- Document management (PDFs, bulletins, dossiers)  
- Fee and finance management with audit trails  
- Communication platform for parents and staff  
- Multi-user system with role-based access  
- Web, Android, and desktop platforms  
Student Lifecycle Management: A single, secure source of truth for every student from admission to alumni, encompassing:

Personal & Demographic Data: Bio data, photos, contact information.

Academic Journey: Year-over-year history, grade transcripts, report cards (bulletins), and admission test results.

Wellness & Safety: Comprehensive health records (allergies, immunizations, conditions) and detailed discipline logs.

Financial Hub: A robust, bank-like system for managing all monetary transactions, including:
Flexible fee structures (tuition, transport, etc.) and tax applications.

Support for multiple payment methods (cash, mobile money, bank transfer).

Automated invoicing, receipting, and tracking of partial or instalment payments.

Unalterable audit trails for complete financial transparency.

Unified Communication Platform: Integrated tools to facilitate seamless interaction between the school and families via SMS and email notifications for grades, fees, attendance, and important announcements.
Role-Based Operational Dashboards: Customized workspaces for every user role, providing immediate access to relevant data, tasks, and key performance indicators (KPIs).

Centralized Document Repository: Secure, cloud-based storage and management of all critical documents (PDFs: report cards, contracts, medical forms) linked directly to student profiles.

**Target Users:**  
- School administration  
- Teachers  
- Finance personnel  
- Parents and guardians  
- Students (via parent access)  

**High-level Goals & Constraints:**  
- Full auditability and traceability of actions  
- Multi-section support and flexible semester/trimester structures  
- Bank-like financial system for fee management  
- Extendable for future modules without restructuring  
- Secure, French-language interface with English code  

---

## 2. Assumptions
- Three school sections managed (Maternelle, Primaire, Technical)  
- Academic reporting supports semesters and trimesters  
- Auditable and traceable system for finances and actions  
- Multi-platform (web, Android, desktop) support  
- Each student has at least one parent/guardian responsible for fees  
- Multiple phone numbers per parent/guardian  
- Document storage in PDF format for bulletins, dossiers, health records  
- Platform improves communication between parents and school  
- Future-proof modular architecture  
- User actions logged for accountability  

---

## 3. Database Schema

| Model | Description | Relations | Notes / Why |
|-------|------------|-----------|-------------|
| Student | Personal & academic info | One-to-many: Parent, Health, SchoolHistory, StudentDocument | Core model; stores essential student info; allows expansion |
| Parent | Parent info (father/mother) | Related to Student | Optional fields; supports separated parents |
| Guardian | Responsible for fees | Related to Student | Can be parent or other guardian; stores contact, profession |
| SchoolHistory | Academic history per student | Related to Student | Multiple years and schools; stores percentage, conduct, bulletin |
| StudentDocument | School documents | Related to Student | PDFs linked to year/class; avoids clutter in Student table |
| Health | Physical and medical info | Related to Student | Stores vision, hearing, mobility, allergies; separate table for clarity |
| AdmissionTest | Admission evaluation | Related to Student | Determines class/option; stores evaluation results |

---

## 4. Progression / Development Log

| Date | Feature / Change | Description | Decision & Reasoning | Notes |
|------|----------------|------------|-------------------|------|
| 2025-08-07 | Student model | Personal info, photo, transportation | Core model; supports ID cards and security | - |
| 2025-08-07 | Parent fields | Father/mother info, multiple phone numbers | Optional; supports separate parents | Flexible design |
| 2025-08-07 | Guardian model | Fee-responsible person | Can be parent or other; full contact info | Prevents confusion on fees |
| 2025-08-07 | SchoolHistory | Academic history | Separate table for multiple years | Flexible reporting |
| 2025-08-07 | StudentDocument | PDFs storage | Linked to student, year, class | Keeps documents organized |
| 2025-08-07 | Health | Medical info | Separate table | Allows future expansion |
| 2025-08-07 | AdmissionTest | Evaluation results | Determines placement | Supports admission workflow |

---

## 5. Bugs / Issues Encountered

| Date | Issue | Possible Solutions | Chosen Solution | Why | Lessons Learned |
|------|-------|-----------------|----------------|-----|----------------|
| 2025-08-07 | Circular FK | Remove FK or restructure | Restructured core models | Avoid circular FK while maintaining relationships | Check FK direction early |
| 2025-08-07 | Optional parent fields | Make required | Keep optional | Supports students with missing data | Flexibility > strict constraints |
| 2025-08-07 | Multiple phone numbers | JSONField or separate model | Separate model | Easier querying and validation | Don’t store structured data in one field |

---

## 6. User Roles and Permissions

| Role | Responsibilities | Allowed Actions | Restricted Actions |
|------|-----------------|----------------|------------------|
| Director of Discipline | Monitor student conduct | View records, log infractions, approve reports | Cannot manage finances or modify personal data |
| Directrice École Maternelle | Manage preschool | View/add/edit student info, assign teachers, track attendance | Cannot manage finances, other sections |
| Directeur École Primaire | Manage primary school | View/add/edit student info, assign teachers, track attendance | Cannot manage finances, other sections |
| School Manager | Operational management | Dashboards for all sections, generate reports, manage users | Cannot handle discipline cases directly |
| Librarian | Library management | Track books, inventory | Cannot access finance or health info |
| Finance Department | Manage fees | Handle fees, payments, generate reports | Cannot modify student records |
| Promoteur | Oversight | Access all dashboards, authorize actions | Cannot modify grades or discipline directly |
| Prefect | Academic oversight | Monitor performance & discipline, generate reports | Cannot access finance/library data |

---

## 7. Fees, Taxes, and Payments

**Fee Structure:** Tuition, exam, library, transport, misc. fees  
**Taxes:** Local school tax, optional donations  
**Payment Modes:** Cash, Bank transfer, Mobile money, Online gateway  
**Payment Handling:** Auditable, partial/instalment payments, automatic receipts, future-proof for new methods  

---

## 8. Dashboards

| Dashboard | User | Key Features |
|-----------|------|-------------|
| Finance | Finance Dept | Track fees, pending payments, generate reports |
| Management | School Manager | Overview of sections, student stats, attendance, financial summary |
| Discipline | Director of Discipline | Track incidents, approve reports |
| Primary School | Director Primaire | Student list, attendance, grades, teacher assignment |
| Maternelle | Directrice Maternelle | Student list, attendance, teacher assignment |
| Promoteur | Promoteur | Overview of all sections, financial, academic, discipline reports |

---

## 9. System Architecture & Tools

**Backend:** Django, PostgreSQL, Django REST Framework, Celery, Redis  
**Frontend:** Vue.js, Tailwind CSS, Alpine.js (optional React for dashboards later)  
**UI/UX:** Modern, functional, cross-platform design; responsive, accessible, professional  
**Other:** Audit logs, notifications (SMS/email), role-based access control, multi-language support  

---

## 10. UI/UX – Multi-Platform Modern Experience

**Platforms:** Web, Android, Desktop  
**Design Inspiration:** Google Apps, Apple Apps, Starlink, Outlook Web  
**Goals:** Intuitive, addictive, functional, cross-platform consistency  
**Login & Onboarding:** Branded, multi-step, optional SSO  
**Dashboards & Pages:** Role-specific, multi-pane layouts, interactive KPIs  
**Forms & Workflows:** Multi-step, inline validation, auto-save, tooltips  
**Navigation & Layout:** Sidebar & top bar, collapsible, search, keyboard shortcuts for desktop  
**Colors:** Deep Blue (#1E3A8A), Cyan (#22D3EE), Green (#10B981), Red (#EF4444), Amber (#F59E0B), Gray (#F9FAFB, #374151)  
**Typography:** Inter or SF Pro; clear hierarchy  
**Animations:** Smooth transitions, micro-interactions, skeleton loaders  
**State & Backend:** Vuex/Pinia, Axios API, real-time updates, offline caching  
**UX Philosophy:** Functional beauty, pride-inducing, delightful micro-interactions, efficiency-first  

---

## 11. Desired Results / Future Considerations
- Track all student, financial, and administrative data reliably  
- Support future modules without changing core models  
- Parent portal for ease-of-use, notifications, document access  
- Dark/light mode toggle  
- Expandable dashboards, components, and analytics  
- Backup, disaster recovery, and security measures  

---

## 12. References
- Django official documentation  
- Vue.js documentation  
- Tailwind CSS documentation  
- Project planning notes and previous design discussions  
- Inspirations: Google Workspace, Apple Apps, Starlink, Microsoft Outlook Web  
