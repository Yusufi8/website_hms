# -*- coding: utf-8 -*-
from odoo import api, fields, models


class HrEmployeeFlags(models.Model):
    _inherit = "hr.employee"

    # One source of truth: hospital_yk's "Hospital Role" field (technical name
    # employee_ids) on the employee form. The back-office Doctor dropdown uses
    # it, and these flags follow it, so the website shows the same doctors.
    is_doctor = fields.Boolean(
        string='Is Doctor',
        compute='_compute_staff_flags',
        store=True,
        help='Set automatically when Hospital Role is Doctor. Doctors are shown in the website booking dropdown.',
    )
    is_nurse = fields.Boolean(
        string='Is Nurse',
        compute='_compute_staff_flags',
        store=True,
        help='Set automatically when Hospital Role is Nurse.',
    )

    @api.depends('employee_ids')
    def _compute_staff_flags(self):
        for employee in self:
            employee.is_doctor = employee.employee_ids == 'doctor'
            employee.is_nurse = employee.employee_ids == 'nurse'


class HospitalPatientPortal(models.Model):
    _inherit = "hospital.patient"

    owner_user_id = fields.Many2one(
        "res.users",
        string="Portal Owner",
        index=True,
        copy=False,
        tracking=True,
        help="Website user who owns and manages this patient record.",
    )

    @api.model_create_multi
    def create(self, vals_list):
        sequence = self.env["ir.sequence"]
        for vals in vals_list:
            if not vals.get("reference") or vals.get("reference") == "New":
                vals["reference"] = sequence.next_by_code("hospital.patient") or "New"
        return super().create(vals_list)


class HospitalAppointmentPortal(models.Model):
    _inherit = "hospital.appointment"

    owner_user_id = fields.Many2one(
        "res.users",
        string="Portal Owner",
        index=True,
        copy=False,
        tracking=True,
        help="Website user who owns and manages this appointment.",
    )

    @api.model_create_multi
    def create(self, vals_list):
        sequence = self.env["ir.sequence"]
        for vals in vals_list:
            if not vals.get("reference") or vals.get("reference") == "New":
                vals["reference"] = sequence.next_by_code("hospital.appointment") or "New"
            if not vals.get("owner_user_id") and vals.get("patient_id"):
                patient = self.env["hospital.patient"].sudo().browse(vals["patient_id"])
                if patient.exists() and patient.owner_user_id:
                    vals["owner_user_id"] = patient.owner_user_id.id
        return super().create(vals_list)


class WebsiteHMSBootstrap(models.Model):
    _inherit = "website"

    @api.model
    def hms_bootstrap_portal(self):
        menu = self.env.ref("website_hms.wm_hospital_root", raise_if_not_found=False)
        Menu = self.env["website.menu"].sudo()
        Page = self.env["website.page"].sudo()

        pages = Page.search([("url", "=", "/hospital")])
        for page in pages:
            view = page.view_id
            if view and view.key and view.key.startswith("website_hms."):
                continue
            page.write({
                "url": "/hospital-legacy-%s" % page.id,
                "is_published": False,
            })

        if not menu:
            return True

        website = self.search([("name", "ilike", "YK")], limit=1) or self.search([], limit=1)
        if not website:
            return True

        root = Menu.search([
            ("website_id", "=", website.id),
            ("parent_id", "=", False),
        ], limit=1)
        if not root:
            return True

        menu.sudo().write({
            "parent_id": root.id,
            "website_id": website.id,
            "sequence": 60,
        })
        return True
