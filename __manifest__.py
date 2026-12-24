{
    'name':
        'Library Management',
    'version': '19.0.1.0.0',
    'category': 'Services',
    'summary': 'Manage books, authors, and members',
    'description': '''
     Library Management
     
     Manage a small library:
     - Books and authors
     - Library members
     - Borrowing and returning books
    ''',
    'sequence': 10,
    'author': 'Name',
    'website': 'www.school_library_management_system.com',
    'license': 'LGPL-3',
        'depends': ['base'],
    'data': [
        'security/library_security.xml',
        'security/ir.model.access.csv',
        'views/library_book_views.xml',
        'views/library_menu.xml',
        'report/borrow_slip_report.xml',
        'report/borrow_slip_template.xml',
    ],
    'installable': True,
    'application': True,
    'auto_install': False,
}