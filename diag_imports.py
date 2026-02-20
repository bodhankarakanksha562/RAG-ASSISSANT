import sys
import os

def log(msg):
    with open('import_diag.log', 'a') as f:
        f.write(msg + '\n')
    print(msg)

if os.path.exists('import_diag.log'):
    os.remove('import_diag.log')

log('Starting diagnostic...')
try:
    log('Importing flask...')
    import flask
    log('Success.')
except Exception as e:
    log(f'Error: {e}')

try:
    log('Importing flask_cors...')
    import flask_cors
    log('Success.')
except Exception as e:
    log(f'Error: {e}')

try:
    log('Importing dotenv...')
    import dotenv
    log('Success.')
except Exception as e:
    log(f'Error: {e}')

try:
    log('Importing chromadb...')
    import chromadb
    log('Success.')
except Exception as e:
    log(f'Error: {e}')

try:
    log('Importing pydantic...')
    import pydantic
    log('Success.')
except Exception as e:
    log(f'Error: {e}')

try:
    log('Importing openai...')
    import openai
    log('Success.')
except Exception as e:
    log(f'Error: {e}')

try:
    log('Importing torch...')
    import torch
    log('Success.')
except Exception as e:
    log(f'Error: {e}')

try:
    log('Importing langchain_openai...')
    import langchain_openai
    log('Success.')
except Exception as e:
    log(f'Error: {e}')

try:
    log('Adding src to path and importing database...')
    sys.path.insert(0, 'src')
    from database import db
    log('Success.')
except Exception as e:
    log(f'Error: {e}')

try:
    log('Importing rag_assistant...')
    from rag_assistant import HALFreeRAGAssistant
    log('Success.')
except Exception as e:
    log(f'Error: {e}')

log('Diagnostics complete.')
