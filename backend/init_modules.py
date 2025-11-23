#!/usr/bin/env python
"""
Initialize modules in the database
Run this script to populate the marketplace with sample modules
"""
import os
import sys
import django

# Add backend to Python path
sys.path.insert(0, os.path.dirname(__file__))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

try:
    django.setup()
except Exception as e:
    print(f"Error setting up Django: {e}")
    sys.exit(1)

from apps.modules.models import Module

def init_modules():
    """Initialize marketplace with sample modules"""
    
    # Don't delete existing modules, just create if they don't exist
    existing_codes = set(Module.objects.values_list('code', flat=True))
    
    modules_data = [
        {
            'name': 'CV-Job Matcher',
            'code': 'cv_job_matcher',
            'description': 'AI-powered CV analysis that matches your resume with real job opportunities from Google Jobs. Uses Llama 3.1 for intelligent matching across 15 countries.',
            'category': 'cv_analysis',
            'price_monthly': 29.99,
            'trial_days': 14,
            'is_active': True,
            'is_featured': True,
            'icon': 'briefcase',
            'features': [
                'Real-time job scraping from Google Jobs',
                'AI-powered matching using Llama 3.1',
                '15 country support',
                'Customizable matching rate threshold',
                'Direct job application links',
                'Salary information when available'
            ],
            'tags': ['AI', 'Job Search', 'Matching', 'Google Jobs'],
            'version': '1.0.0'
        },
        {
            'name': 'ATS Checker',
            'code': 'ats_checker',
            'description': 'Comprehensive ATS (Applicant Tracking System) compatibility checker. Analyzes your CV for ATS optimization using Llama 3.1 AI to ensure maximum visibility.',
            'category': 'cv_analysis',
            'price_monthly': 19.99,
            'trial_days': 14,
            'is_active': True,
            'is_featured': True,
            'icon': 'check-circle',
            'features': [
                'ATS compatibility score (0-100)',
                'Keyword optimization analysis',
                'Missing sections detection',
                'Contact information validation',
                'Action verbs and quantified achievements analysis',
                'Actionable improvement suggestions'
            ],
            'tags': ['ATS', 'CV Analysis', 'Optimization'],
            'version': '1.0.0'
        },
        {
            'name': 'Advanced CV Analyzer',
            'code': 'advanced_analyzer',
            'description': 'Deep dive into your CV with comprehensive analysis including skills extraction, experience evaluation, and education assessment.',
            'category': 'cv_analysis',
            'price_monthly': 24.99,
            'trial_days': 14,
            'is_active': True,
            'is_featured': False,
            'icon': 'file-text',
            'features': [
                'Skills extraction and categorization',
                'Experience timeline analysis',
                'Education verification',
                'Language proficiency detection',
                'Certifications tracking',
                'Career progression insights'
            ],
            'tags': ['CV Analysis', 'Skills', 'Experience'],
            'version': '1.0.0'
        },
        {
            'name': 'Interview Simulator',
            'code': 'interview_simulator',
            'description': 'Practice technical and behavioral interviews with AI-powered feedback. Get real-time coaching and improve your interview performance.',
            'category': 'interview_prep',
            'price_monthly': 34.99,
            'trial_days': 7,
            'is_active': True,
            'is_featured': True,
            'icon': 'mic',
            'features': [
                'Technical interview practice',
                'Behavioral question simulation',
                'Speech-to-text integration',
                'Text-to-speech responses',
                'Performance scoring',
                'Industry-specific scenarios'
            ],
            'tags': ['Interview', 'Practice', 'AI Coaching', 'STT', 'TTS'],
            'version': '1.0.0'
        },
        {
            'name': 'Code Assessment',
            'code': 'code_assessment',
            'description': 'Evaluate coding skills with automated assessments and detailed feedback across multiple programming languages.',
            'category': 'technical_assessment',
            'price_monthly': 39.99,
            'trial_days': 7,
            'is_active': True,
            'is_featured': False,
            'icon': 'code',
            'features': [
                'Multi-language support',
                'Automated test execution',
                'Code quality analysis',
                'Performance benchmarking',
                'Detailed feedback reports',
                'Custom assessment creation'
            ],
            'tags': ['Coding', 'Assessment', 'Testing'],
            'version': '1.0.0'
        },
        {
            'name': 'Salary Insights',
            'code': 'salary_insights',
            'description': 'Get accurate salary data and market insights for your role and location. Make informed career decisions.',
            'category': 'career_tools',
            'price_monthly': 14.99,
            'trial_days': 14,
            'is_active': True,
            'is_featured': False,
            'icon': 'dollar-sign',
            'features': [
                'Market salary data by role',
                'Location-based compensation',
                'Experience-level ranges',
                'Benefits analysis',
                'Negotiation strategies',
                'Career growth projections'
            ],
            'tags': ['Salary', 'Market Data', 'Career'],
            'version': '1.0.0'
        }
    ]
    
    created_count = 0
    updated_count = 0
    
    for module_data in modules_data:
        code = module_data['code']
        
        if code in existing_codes:
            # Update existing module
            module = Module.objects.get(code=code)
            for key, value in module_data.items():
                if key != 'code':
                    setattr(module, key, value)
            module.save()
            print(f'✓ Updated module: {module.name} (${module.price_monthly}/month)')
            updated_count += 1
        else:
            # Create new module
            module = Module.objects.create(**module_data)
            print(f'✓ Created module: {module.name} (${module.price_monthly}/month)')
            created_count += 1
    
    total = Module.objects.count()
    print(f'\n{"="*60}')
    print(f'Summary:')
    print(f'  - Created: {created_count} modules')
    print(f'  - Updated: {updated_count} modules')
    print(f'  - Total in database: {total} modules')
    print(f'{"="*60}')
    
    # Verify all modules are active
    active_count = Module.objects.filter(is_active=True).count()
    print(f'\nActive modules: {active_count}/{total}')
    
    if active_count == 0:
        print('⚠️  WARNING: No active modules found!')
    else:
        print('✓ Modules are ready for marketplace')

if __name__ == '__main__':
    print('Initializing modules...\n')
    try:
        init_modules()
    except Exception as e:
        print(f'\n❌ Error: {e}')
        import traceback
        traceback.print_exc()
        sys.exit(1)
