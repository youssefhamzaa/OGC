import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from apps.modules.models import Module
from decimal import Decimal

modules = [
    {
        'code': 'cv-analysis',
        'name': 'CV Analysis Pro',
        'description': 'Advanced CV parsing and analysis with AI-powered insights.',
        'icon': 'document-text',
        'price_monthly': Decimal('29.99'),
        'price_annual': Decimal('299.99'),
        'price_lifetime': Decimal('999.99'),
        'trial_days': 14,
        'is_active': True,
        'is_featured': True,
        'version': '1.2.0',
        'category': 'Recruitment',
    },
    {
        'code': 'ats-checker',
        'name': 'ATS Compatibility Checker',
        'description': 'Analyze CVs for ATS compatibility with detailed reports.',
        'icon': 'check-circle',
        'price_monthly': Decimal('19.99'),
        'price_annual': Decimal('199.99'),
        'price_lifetime': Decimal('699.99'),
        'trial_days': 7,
        'is_active': True,
        'is_featured': True,
        'version': '1.0.5',
        'category': 'Recruitment',
    },
    {
        'code': 'interview-simulator',
        'name': 'AI Interview Simulator',
        'description': 'Practice interviews with AI-powered simulator.',
        'icon': 'microphone',
        'price_monthly': Decimal('39.99'),
        'price_annual': Decimal('399.99'),
        'price_lifetime': Decimal('1299.99'),
        'trial_days': 14,
        'is_active': True,
        'is_featured': True,
        'version': '2.0.1',
        'category': 'Career Development',
    },
    {
        'code': 'advanced-cv-analytics',
        'name': 'Advanced CV Analytics',
        'description': 'Deep insights and analytics for CV evaluation.',
        'icon': 'chart-bar',
        'price_monthly': Decimal('79.99'),
        'price_annual': Decimal('799.99'),
        'price_lifetime': Decimal('2499.99'),
        'trial_days': 14,
        'is_active': True,
        'is_featured': False,
        'version': '1.5.0',
        'category': 'Recruitment',
    },
    {
        'code': 'job-matcher',
        'name': 'Job Match Engine',
        'description': 'Intelligent job-candidate matching algorithm.',
        'icon': 'users',
        'price_monthly': Decimal('49.99'),
        'price_annual': Decimal('499.99'),
        'price_lifetime': Decimal('1599.99'),
        'trial_days': 14,
        'is_active': True,
        'is_featured': False,
        'version': '1.3.2',
        'category': 'Recruitment',
    },
]

count = 0
for module_data in modules:
    module, created = Module.objects.update_or_create(
        code=module_data['code'],
        defaults=module_data
    )
    if created:
        count += 1
        print(f'✅ Created: {module.name}')
    else:
        print(f'🔄 Updated: {module.name}')

print(f'\n📊 Total: {Module.objects.count()} modules in database')
