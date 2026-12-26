# -*- coding: utf-8 -*-
"""is_doctor / is_nurse now follow hospital_yk's Hospital Role
(field employee_ids, labelled "Employee Type" before).

Before 18.0.4.1.0 they were plain checkboxes, separate from that field.
Keep every employee who was already flagged: if their role is
empty, set it from the old flag. Then make the stored flags match
the role (the computed field is not recalculated on its own when an
existing column becomes computed).
"""


def migrate(cr, version):
    if not version:
        return
    cr.execute("""
        UPDATE hr_employee SET employee_ids = 'doctor'
         WHERE is_doctor IS TRUE AND employee_ids IS NULL
    """)
    cr.execute("""
        UPDATE hr_employee SET employee_ids = 'nurse'
         WHERE is_nurse IS TRUE AND employee_ids IS NULL
    """)
    cr.execute("""
        UPDATE hr_employee
           SET is_doctor = COALESCE(employee_ids = 'doctor', FALSE),
               is_nurse = COALESCE(employee_ids = 'nurse', FALSE)
    """)
