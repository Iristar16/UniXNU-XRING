"""Print a compact CSV of all scenario winners, using MiB for byte counts."""
import csv
import json
from pathlib import Path
import sys

M = 1 << 20
data = json.loads(Path(sys.argv[1]).read_text())
out = csv.writer(sys.stdout, lineterminator='\n')
out.writerow(['page_KiB','twig_MiB','offset_KiB','slots_each','window_GiB','distinct_starts',
              'default_base_MiB','default_coverage_MiB','floor_MiB','base_MiB','inside_MiB',
              'outside_MiB','coverage_MiB','gain_over_default_MiB','inside_beyond_adt_MiB'])
for row in data['sweep']['rows']:
    for case in row['choices']:
        d,b = case['default'],case['best']
        out.writerow([row['page']//1024,row['twig']//M,row['offset']//1024,row['slots'],
                      case['size']//(1024*M),case['distinct'],d['base']/M,d['coverage']/M,
                      b['floor']/M,b['base']/M,b['inside']/M,b['outside']/M,b['coverage']/M,
                      (b['coverage']-d['coverage'])/M,b['inside_beyond_adt']/M])
