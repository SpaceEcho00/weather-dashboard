# TODO - Fix undefined city/lat/lon in clean_app.py


- [x] Move `get_cached_data()` definition (decorated with `@st.cache_data`) to top-level scope (outside `create_dashboard()`).

- [x] Ensure `with st.spinner(f"Fetching weather data for {city}..."):` and `df, data = get_cached_data(lat, lon, forecast_days)` are inside `create_dashboard()` with correct indentation.

- [ ] Ensure `if df is not None:` is aligned with the spinner block (not inside any other function).
- [ ] Re-run a quick syntax parse check: `python -c "import ast; ast.parse(open('clean_app.py','r',encoding='utf-8').read()); print('parse ok')"`.
- [ ] (Optional) Run the Streamlit app to confirm no NameError: `streamlit run clean_app.py`.

