"""Post hoc price intersection, using the observed medians as fixed inputs."""
import json
from pathlib import Path
import sys

for path in sys.argv[1:]:
    rows = json.loads(Path(path).read_text())['results']
    for margin in (0,.05):
        lower,upper = 0,float('inf')
        for row in rows:
            h = row['arms']['H']
            for a in 'LTM':
                b = row['arms'][a]
                # intercept + slope * price <= 0
                intercept = h['cpu_ns']-(1-margin)*b['cpu_ns']
                slope = h['extra_units']-(1-margin)*b['extra_units']
                if slope<0:
                    lower = max(lower,-intercept/slope)
                elif slope>0:
                    upper = min(upper,-intercept/slope)
                elif intercept>0:
                    upper = -1
        print(path,margin,lower,upper,'empty' if lower>upper else 'nonempty')
