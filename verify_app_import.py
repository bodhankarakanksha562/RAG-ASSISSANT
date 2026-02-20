import sys
import os
import time

def log(msg):
    with open('import_verify.log', 'a') as f:
        f.write(msg + '\n')
    print(msg)

if os.path.exists('import_verify.log'):
    os.remove('import_verify.log')

log('Starting import verification of app.py...')
start_time = time.time()
try:
    import app
    elapsed = time.time() - start_time
    log(f'Success! app.py imported in {elapsed:.2f} seconds.')
except Exception as e:
    log(f'Error importing app.py: {e}')

log('Verification complete.')
