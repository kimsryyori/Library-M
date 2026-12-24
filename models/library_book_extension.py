from odoo import models, fields


class LibraryBookExtension(models.Model):
    _inherit = 'library.book'

    edition = fields.Char(
        string='Edition'
    )