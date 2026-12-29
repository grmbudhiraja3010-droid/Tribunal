# Archived Access & Instructor Gate Reference (Inactive)

This file preserves the removed `TRIBUNAL_ACCESS_CODE` and `TRIBUNAL_INSTRUCTOR_CODE` gate design so it can be re-enabled later if desired. **None of this is active in the current deployed application.**

## 1. Environment Variables (Previously Required on Render)

- `TRIBUNAL_ACCESS_CODE`: random 32+ character course access password gating the entire app (`app.py:gate()` and `src/hosted.py:configure()`).
- `TRIBUNAL_INSTRUCTOR_CODE`: separate random 32+ character instructor password gating paid OpenRouter execution (`ui/safety.py` and `app.py:setup()`).

## 2. Reference Code Snippets (Inactive)

### `src/hosted.py` (`configure`)
```python
code = env.get('TRIBUNAL_ACCESS_CODE', '')
if len(code.strip()) < 32:
    raise ValueError
```

### `app.py` (`gate` & `setup`)
```python
def gate():
    secret = os.environ.get('TRIBUNAL_ACCESS_CODE', '')
    if not secret:
        st.error('Hosted access is disabled. Ask the administrator to configure course access.')
        st.stop()
    if not st.session_state.get('access_granted'):
        st.title('Tribunal')
        st.write('Private course review · Enter your course access code to examine the case.')
        with st.form('access', clear_on_submit=True):
            code = st.text_input('Course access code', type='password')
            if st.form_submit_button('Enter Tribunal'):
                if hmac.compare_digest(code.encode(), secret.encode()):
                    st.session_state.access_granted = True
                    st.rerun()
                st.error('Invalid access code.')
        st.stop()
```

```python
# Inside setup() when live and hosted():
with st.form(f'paid_{version}_{state.epoch}', clear_on_submit=True, enter_to_submit=False):
    code = st.text_input('Instructor access code', type='password')
    confirmed = st.checkbox('I authorize this paid run')
    clicked = st.form_submit_button(action, type='primary', width='stretch', disabled=disabled)
```

### `ui/safety.py` (`hosted_live_settings` & `execution_slot`)
```python
instructor = os.getenv('TRIBUNAL_INSTRUCTOR_CODE', '')
access = os.getenv('TRIBUNAL_ACCESS_CODE', '')
if len(instructor.strip()) < 32 or len(access.strip()) < 32 or instructor == access:
    raise LiveConfigurationError('Set distinct course and instructor codes of at least 32 characters.')
# Inside execution_slot():
if not course_access:
    raise PermissionError('Course access is not active. Sign in again before starting a run.')
if not hmac.compare_digest(code.encode(), instructor.encode()):
    raise PermissionError('Paid execution requires a separate instructor authorization. The instructor code was not accepted.')
```
