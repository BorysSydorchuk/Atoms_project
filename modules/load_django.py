"""Bootstraps Django so standalone scripts in this folder can use the ORM."""

import sys
import os
import django

sys.path.append('D:/Python/Atoms/brain/braincomua_project')
os.environ['DJANGO_SETTINGS_MODULE'] = 'braincomua_project.settings'
django.setup()