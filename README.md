# YK Hospital Website Portal (website_hms)

An Odoo 18 website add-on for [hospital_yk](https://github.com/Yusufi8/hospital_yk). It lets patients and families register patients and book appointments online, and each account sees only its own records.

## The problem → what I built

Patients had to call the front desk to register or book, and staff typed everything in again.
I built a public hospital page and a logged-in self-service area on the Odoo website. Users create patients and book appointments themselves, and record rules keep each account's data private.

## What it does

- **Public page `/hospital`:** a landing page with live counts (patients, appointments, upcoming visits) and links to register a patient, book an appointment and open the dashboards. A "Hospital" item is added to the website menu.
- **Personal dashboard `/hospital/dashboard`:** shows your patient and appointment counts, upcoming and confirmed visits, and recent records.
- **Admin dashboard `/hospital/dashboard/admin`:** shows totals for all patients and appointments, counts by status, and recent and upcoming lists. It is for Odoo administrators only; other users are redirected.
- **My Patients:** a list with search by name, reference or mobile. Create, edit and delete with server-side checks: name, gender and mobile are required, and guardian relation must be valid. A patient with appointments cannot be deleted.
- **My Appointments:** book with patient, date and time, doctor, priority and notes. Patients are limited to your own account, and the doctor list shows only employees whose Hospital Role is Doctor (the same list as the back office). You can edit appointments, and delete them under hospital_yk's rule (draft or cancelled only).
- **Ownership:** a new "Portal Owner" field on patients and appointments. An appointment takes its owner from the patient. Record rules limit portal users to records they own, and administrators can open any record.
- **Doctor and nurse flags:** adds `is_doctor` and `is_nurse` to employees. They are set automatically from hospital_yk's Hospital Role (Doctor or Nurse), so there is one place to mark a doctor. It also fills in patient and appointment references from the hospital_yk sequences on create.
- **Front-end touches:** flash messages that fade out, confirm dialogs before delete, and active menu highlighting (custom CSS and JS in `web.assets_frontend`).
- **Install hook:**
  - makes sure the flag columns exist;
  - moves any old website page at `/hospital` to a legacy URL so the controller route wins;
  - attaches the menu to the website.

## Routes

All routes are `type='http'` and `website=True`. POST routes keep Odoo's CSRF check on.

| Route | Method | Auth |
|---|---|---|
| `/hospital` | GET | public |
| `/hospital/dashboard` | GET | user |
| `/hospital/dashboard/admin` | GET | user (admins only) |
| `/hospital/my-patients` | GET | user |
| `/hospital/create-patient` | GET | user |
| `/hospital/create-patient/submit` | POST | user |
| `/hospital/patient/<int:patient_id>/edit` | GET | user |
| `/hospital/patient/<int:patient_id>/update` | POST | user |
| `/hospital/patient/<int:patient_id>/delete` | POST | user |
| `/hospital/my-appointments` | GET | user |
| `/hospital/book-appointment` | GET | user |
| `/hospital/book-appointment/submit` | POST | user |
| `/hospital/appointment/<int:appointment_id>/edit` | GET | user |
| `/hospital/appointment/<int:appointment_id>/update` | POST | user |
| `/hospital/appointment/<int:appointment_id>/delete` | POST | user |

## Tech

Python, Odoo ORM (model inheritance, `create` overrides), HTTP controllers, QWeb website templates, access rights and `ir.rule` record rules for portal users, a `post_init_hook`, and front-end CSS and JavaScript assets.

## Install

Odoo 18.0 (manifest version `18.0.4.1.0`).

1. Install [hospital_yk](https://github.com/Yusufi8/hospital_yk) first.
2. Copy the `website_hms` folder into your Odoo addons path and restart Odoo.
3. Apps > Update Apps List, search "YK Hospital Website Portal", and click Install.
4. Mark your doctors: Employees > open the employee > set **Hospital Role** to Doctor (the field comes from hospital_yk). They then appear in the website booking list and in the back-office Doctor list.

Upgrading from 18.0.4.0.0: employees that had `is_doctor` (or `is_nurse`) ticked and no Hospital Role get Hospital Role Doctor (or Nurse), so nobody drops out of the booking list.

Depends on: base, web, hospital_yk, hr, website, portal.

Built by Yusuf Khan · https://yusufi8.github.io
