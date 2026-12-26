from extensions import cache
def cache_key_all_doctors():
    return 'doctors:all'

def cache_key_doctor(doctor_id):
    return f'doctors:{doctor_id}'

def cache_key_departments():
    return 'departments:all'

def cache_key_patient_doctors_search(q):
    return f'patient:doctors:search:{q.lower().strip()}'



def invalidate_doctor_cache(doctor_id=None):
    cache.delete(cache_key_all_doctors())
    if doctor_id:
        cache.delete(cache_key_doctor(doctor_id))
    cache.clear()


def invalidate_department_cache():
    cache.delete(cache_key_departments())