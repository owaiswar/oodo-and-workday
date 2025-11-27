from odoo import models, fields, api
import requests

class WorkdayLeaveSync(models.Model):
    _name = 'workday.leave.sync'
    _description = 'Sync Leave Data from Workday'

    @api.model
    def sync_leave(self):
        url = 'https://api.workday.com/leaves'
        try:
            res = requests.get(url, timeout=20)
            res.raise_for_status()
            leaves = res.json() or []
        except Exception:
            leaves = []

        for l in leaves:
            employee = self.env['hr.employee'].search([('workday_id', '=', l.get('emp_id'))], limit=1)
            if not employee:
                continue

            leave_vals = {
                'employee_id': employee.id,
                'date_from': l.get('start'),
                'date_to': l.get('end'),
                'name': l.get('reason', 'Workday leave')
            }
            rec = self.env['hr.leave'].create(leave_vals)

            # Update payroll note (simple example)
            payslip = self.env['hr.payslip'].search([('employee_id', '=', employee.id)], limit=1)
            if payslip:
                payslip.write({'note': 'Updated from Workday leave sync'})
