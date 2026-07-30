# ============================================================
# DISABLED on 2026-07-30 at the owner's request.
# This script used ATTOM's property/snapshot SEARCH endpoint,
# which this plan does NOT support - it spent API calls with no
# result. There are NO automated/daily updates. Data is collected
# ONLY when you choose to run the fetch buttons yourself.
#
# To collect data manually, use the working fetchers instead:
#     cd C:\Users\mahta\Downloads\tnparcels\_build
#     python attom_fetch.py YOUR_KEY          (large 500+ ac)
#     python attom_fetch_mid.py YOUR_KEY      (midsize 250-500 ac)
#
# The original code is preserved as land_values_update.py.bak_disabled
# ============================================================
print("land_values_update.py is DISABLED. No automated updates run.")
print("Use attom_fetch.py / attom_fetch_mid.py manually if you need data.")
raise SystemExit(0)
