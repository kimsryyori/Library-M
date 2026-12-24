from odoo import models, fields, api
from odoo.exceptions import UserError, ValidationError
from datetime import date, timedelta


class LibraryBook(models.Model):
    _name = 'library.book'
    _description = 'Library Book'

    # Basic Information
    name = fields.Char(string='Book', required=True)
    author = fields.Char(string='Author')
    isbn = fields.Char(string='ISBN')
    publish_date = fields.Date(string='Publication Date')
    pages = fields.Integer(string='Number of Pages')
    description = fields.Text(string='Description')

    image_1920 = fields.Image (
        string ="Book Cover",
        max_width =1920,
        max_height =1920
    )

    # Archive
    active = fields.Boolean(
        string='Active',
        default=True
    )

    # Additional Information
    publisher = fields.Char(string='Publisher')
    language = fields.Char(string='Language')

    # Relationships
    category_id = fields.Many2one(
        'library.category',
        string='Category'
    )

    author_ids = fields.Many2many(
        'library.author',
        'library_book_author_rel',
        'book_id',
        'author_id',
        string='Authors'
    )

    # Borrowing Workflow
    state = fields.Selection(
        [
            ('draft', 'Draft'),
            ('borrowed', 'Borrowed'),
            ('returned', 'Returned'),
        ],
        string='Status',
        default='draft',
        required=True,
    )

    borrower_id = fields.Many2one(
        'res.partner',
        string='Borrower'
    )

    borrow_date = fields.Date(
        string='Borrow Date',
        readonly=True
    )

    return_date = fields.Date(
        string='Return Date',
        readonly=True
    )

    # Loan Period
    loan_period_days = fields.Integer(
        string='Loan Period (Days)',
        default=14,
        required=True
    )

    # Computed Field
    is_overdue = fields.Boolean(
        string="Is Overdue",
        compute="_compute_is_overdue",
        store=True
    )

    # SQL Constraint
    _sql_constraints = [
        (
            'unique_isbn',
            'UNIQUE(isbn)',
            'ISBN must be unique'
        ),
    ]

    # CRUD / API Model Practice
    @api.model
    def create_simple_book(self):
        return self.create({
            'name': 'Python Programming',
            'author': 'John',
            'pages': 300,
        })

    # Validation
    @api.constrains('publish_date')
    def _check_publish_date(self):
        for record in self:
            if record.publish_date and record.publish_date > date.today():
                raise ValidationError(
                    "Publication Date cannot be in the future!"
                )

    # Computed Field
    @api.depends('borrow_date', 'loan_period_days', 'state')
    def _compute_is_overdue(self):
        today = fields.Date.today()

        for record in self:
            if record.state == 'borrowed' and record.borrow_date:
                deadline = record.borrow_date + timedelta(
                    days=record.loan_period_days
                )
                record.is_overdue = today > deadline
            else:
                record.is_overdue = False

    # Borrow Action
    def action_borrow(self):
        for record in self:
            if record.state == 'borrowed':
                raise UserError(
                    "This book is already borrowed!"
                )

            borrower = self.env.user.partner_id

            if not borrower:
                raise UserError(
                    "Your user account has no linked contact."
                )

            record.sudo().write({
                'state': 'borrowed',
                'borrower_id': borrower.id,
                'borrow_date': fields.Date.today(),
                'return_date': False,
            })

    # Return Action
    def action_return(self):
        for record in self:
            if record.state != 'borrowed':
                raise UserError(
                    "Only borrowed books can be returned."
                )

            if not self.env.user.has_group(
                'library_management.group_library_librarian'
            ) and record.borrower_id != self.env.user.partner_id:
                raise UserError(
                    "You cannot return another user's book."
                )

            record.sudo().write({
                'state': 'returned',
                'return_date': fields.Date.today(),
                'borrower_id': False,
            })
