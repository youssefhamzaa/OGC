"""
Management command to populate the marketplace with available modules
"""
from django.core.management.base import BaseCommand
from apps.modules.models import Module
from decimal import Decimal


class Command(BaseCommand):
    help = 'Populate the marketplace with available modules'

    def handle(self, *args, **options):
        modules_data = [
            {
                'code': 'cv-analysis',
                'name': 'CV Analysis Pro',
                'description': 'Advanced CV parsing and analysis with AI-powered insights. Extract skills, experience, education, and generate compatibility scores.',
                'icon': 'document-text',
                'price_monthly': Decimal('29.99'),
                'price_annual': Decimal('299.99'),
                'price_lifetime': Decimal('999.99'),
                'trial_days': 14,
                'is_active': True,
                'is_featured': True,
                'version': '1.2.0',
                'category': 'Recruitment',
                'tags': ['AI', 'CV', 'Parsing', 'Analysis', 'Recruitment'],
                'features': [
                    'Automatic CV parsing and data extraction',
                    'Skills and experience analysis',
                    'Education verification',
                    'Job compatibility scoring',
                    'Export to multiple formats',
                    'Batch processing support'
                ],
                'requirements': ['Python 3.8+', 'PostgreSQL 12+'],
            },
            {
                'code': 'ats-checker',
                'name': 'ATS Compatibility Checker',
                'description': 'Analyze CVs for ATS (Applicant Tracking System) compatibility. Get detailed reports with optimization suggestions.',
                'icon': 'check-circle',
                'price_monthly': Decimal('19.99'),
                'price_annual': Decimal('199.99'),
                'price_lifetime': Decimal('699.99'),
                'trial_days': 7,
                'is_active': True,
                'is_featured': True,
                'version': '1.0.5',
                'category': 'Recruitment',
                'tags': ['ATS', 'Optimization', 'Compatibility', 'Recruitment'],
                'features': [
                    'ATS compatibility score (0-100)',
                    'Format and structure analysis',
                    'Keyword optimization suggestions',
                    'Section structure validation',
                    'Contact information check',
                    'Detailed improvement reports'
                ],
                'requirements': ['Python 3.8+'],
            },
            {
                'code': 'interview-simulator',
                'name': 'AI Interview Simulator',
                'description': 'Practice interviews with AI-powered simulator featuring real-time voice interaction and instant feedback.',
                'icon': 'microphone',
                'price_monthly': Decimal('39.99'),
                'price_annual': Decimal('399.99'),
                'price_lifetime': Decimal('1299.99'),
                'trial_days': 14,
                'is_active': True,
                'is_featured': True,
                'version': '2.0.1',
                'category': 'Career Development',
                'tags': ['AI', 'Interview', 'Practice', 'Voice', 'Training'],
                'features': [
                    'Real-time voice interaction with AI',
                    'Text-to-Speech (TTS) for questions',
                    'Speech-to-Text (STT) for answers',
                    'Instant feedback and scoring',
                    'Multiple interview types (technical, behavioral, case)',
                    'Performance analytics and history',
                    'Industry-specific question banks'
                ],
                'requirements': ['Python 3.8+', 'Ollama/Llama 3.1', 'Audio codecs'],
            },
            {
                'code': 'advanced-cv-analytics',
                'name': 'Advanced CV Analytics',
                'description': 'Deep insights and analytics for CV evaluation with batch processing and predictive models.',
                'icon': 'chart-bar',
                'price_monthly': Decimal('79.99'),
                'price_annual': Decimal('799.99'),
                'price_lifetime': Decimal('2499.99'),
                'trial_days': 14,
                'is_active': True,
                'is_featured': False,
                'version': '1.5.0',
                'category': 'Recruitment',
                'tags': ['Analytics', 'AI', 'Batch Processing', 'Enterprise'],
                'features': [
                    'Batch CV processing (up to 1000 CVs)',
                    'Semantic skill matching',
                    'Career progression analysis',
                    'Salary prediction models',
                    'Geographic mobility insights',
                    'Visual analytics dashboard',
                    'Export to Excel/PDF',
                    'API integration',
                    'Team collaboration features'
                ],
                'requirements': ['Python 3.8+', 'PostgreSQL 12+', 'Redis'],
            },
            {
                'code': 'job-matcher',
                'name': 'Job Match Engine',
                'description': 'Intelligent AI-powered job-candidate matching with advanced algorithms for perfect job-candidate pairs.',
                'icon': 'users',
                'price_monthly': Decimal('49.99'),
                'price_annual': Decimal('499.99'),
                'price_lifetime': Decimal('1599.99'),
                'trial_days': 14,
                'is_active': True,
                'is_featured': False,
                'version': '1.3.2',
                'category': 'Recruitment',
                'tags': ['Matching', 'AI', 'Job Board', 'Recruitment'],
                'features': [
                    'Skill-based matching algorithm',
                    'Location and remote work preferences',
                    'Salary expectations matching',
                    'Education requirements analysis',
                    'Experience level matching',
                    'Company culture fit assessment',
                    'Real-time match scoring',
                    'Automated candidate ranking',
                    'Diversity & inclusion filters'
                ],
                'requirements': ['Python 3.8+', 'PostgreSQL 12+'],
            },
        ]

        created_count = 0
        updated_count = 0

        for module_data in modules_data:
            module, created = Module.objects.update_or_create(
                code=module_data['code'],
                defaults=module_data
            )
            if created:
                created_count += 1
                self.stdout.write(
                    self.style.SUCCESS(f'✅ Created: {module.name}')
                )
            else:
                updated_count += 1
                self.stdout.write(
                    self.style.WARNING(f'🔄 Updated: {module.name}')
                )

        self.stdout.write(
            self.style.SUCCESS(
                f'\n📊 Summary: {created_count} created, {updated_count} updated'
            )
        )
        self.stdout.write(
            self.style.SUCCESS(
                f'Total modules: {Module.objects.count()}'
            )
        )
