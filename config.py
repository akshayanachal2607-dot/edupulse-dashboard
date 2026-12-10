# config.py - ella thresholds inge maathalaam
ATTENDANCE_MIN = 75
AVERAGE_MIN = 40
DECLINE_DROP = 15
PASS_MARK = 40
WEIGHTS = {"attendance": 0.4, "average": 0.4, "trend": 0.2}
# Risk score scaling (analysis.py use pannum)
ATT_SAFE = 90          # attendance idhukku mela irundha attendance risk = 0
AVG_SAFE = 70          # average idhukku mela irundha average risk = 0
TREND_MAX_DROP = 30    # idha vida adhigama drop aanalum trend risk = 100
HIGH_SCORE = 40        # risk_score idha vida mela irundha High