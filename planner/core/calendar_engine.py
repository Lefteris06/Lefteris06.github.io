"""Undated week / month / day sequencing.

The books carry no fixed year. Months show weekday columns with blank date
boxes; weeks are numbered W1-W53; daily pages carry a blank date field. What
the engine does provide is a stable, deterministic mapping between blocks so
navigation can be wired without inventing a calendar year.
"""

MONTHS = ["January", "February", "March", "April", "May", "June",
          "July", "August", "September", "October", "November", "December"]
MONTH_ABBR = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN",
              "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]

# 366-day model so the daily block covers a leap year without reflow.
MONTH_LEN = [31, 29, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
assert sum(MONTH_LEN) == 366

WEEKDAYS_MON = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
WEEKDAYS_SUN = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
WD_ABBR = {"Monday": "MON", "Tuesday": "TUE", "Wednesday": "WED", "Thursday": "THU",
           "Friday": "FRI", "Saturday": "SAT", "Sunday": "SUN"}

TOTAL_WEEKS = 53
TOTAL_DAYS = 366
QUARTER_MONTHS = {1: (1, 2, 3), 2: (4, 5, 6), 3: (7, 8, 9), 4: (10, 11, 12)}


class Calendar:
    def __init__(self, week_start="monday"):
        self.week_start = week_start
        self.weekdays = WEEKDAYS_MON if week_start == "monday" else WEEKDAYS_SUN
        self.weekday_abbr = [WD_ABBR[d] for d in self.weekdays]
        self.weekend_cols = [5, 6] if week_start == "monday" else [0, 6]

    # ---- month <-> day ------------------------------------------------------
    @staticmethod
    def month_day_offset(m):
        """0-based index of the first daily page of month m (1-12)."""
        return sum(MONTH_LEN[:m - 1])

    @staticmethod
    def day_index(m, d):
        """Global 1-based daily page index for day d of month m."""
        return Calendar.month_day_offset(m) + d

    @staticmethod
    def day_to_month(day):
        """(month, day_of_month) for a global 1-based day index."""
        acc = 0
        for i, n in enumerate(MONTH_LEN, start=1):
            if day <= acc + n:
                return i, day - acc
            acc += n
        raise ValueError(day)

    # ---- month <-> week -----------------------------------------------------
    @staticmethod
    def month_weeks(m):
        """Weeks (1-based) allocated to month m. 4 or 5 weeks each, 53 total."""
        lo = (m - 1) * TOTAL_WEEKS // 12 + 1
        hi = m * TOTAL_WEEKS // 12
        return list(range(lo, hi + 1))

    @staticmethod
    def week_to_month(w):
        for m in range(1, 13):
            if w in Calendar.month_weeks(m):
                return m
        return 12

    @staticmethod
    def quarter_of(m):
        return (m - 1) // 3 + 1

    # ---- week <-> day -------------------------------------------------------
    @staticmethod
    def week_days(w):
        """7 global day indices for week w, clamped into range."""
        start = (w - 1) * 7 + 1
        return [min(start + i, TOTAL_DAYS) for i in range(7)]

    @staticmethod
    def day_week(day):
        return min((day - 1) // 7 + 1, TOTAL_WEEKS)


assert sum(len(Calendar.month_weeks(m)) for m in range(1, 13)) == TOTAL_WEEKS
