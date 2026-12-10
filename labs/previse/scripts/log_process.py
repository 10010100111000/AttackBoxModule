#!/usr/bin/python
import csv
import sys

delimiter_name = sys.argv[1]
delimiters = {'comma': ',', 'space': ' ', 'tab': '\t'}
if delimiter_name not in delimiters:
    sys.exit(1)

delimiter = delimiters[delimiter_name]
source = '/var/www/file_access.log'
target = '/var/www/out.log'
with open(source, 'r') as src, open(target, 'w') as dst:
    reader = csv.reader(src, delimiter=',')
    writer = csv.writer(dst, delimiter=delimiter)
    for row in reader:
        writer.writerow(row)
print('Log data generated')
