import json
import re

def correct_data_by_type (data, type):
  if type == 1:
    return data
  if type == 3:
    return float(data)
  return int(data)

def parse_row (row_data, types):
  row_string = row_data["Value"]

  columns = re.split("(?<!\\\)\|", row_string)
  columns.pop()

  checktypes = types.copy()
  checktypes.insert(0, 1)
  
  return [correct_data_by_type(data, type) for data, type in zip(columns, checktypes)]


def unparse_row (row_data):
  escaped_row = [col.replace("|", "\\|") for col in row_data]
  return "|".join(escaped_row) + '|'


def parse_table (json_string):
  table_dict = json.loads(json_string)
  table_data = table_dict["Children"]
  
  table = {}
  table['id'] = table_data[1]["Name"]
  
  # Grab Record Count Info
  table_props = table_data[0]["Properties"]
  table['row_count'] = next(filter(
    lambda prop: prop["Name"] == "rowCount", table_props
  ))["Value"]

  table['col_count'] = next(filter(
    lambda prop: prop["Name"] == "columnCount", table_props
  ))["Value"]
  
  table['rows'] = []
  
  # Grab Column Info
  table_col_data_type_props = list(filter(lambda prop: re.search("-type$", prop["Name"]), table_props))
  column_types = [prop["Value"] for prop in table_col_data_type_props]
  table['rows'].append(column_types)
  
  table_col_name_props = list(filter(lambda prop: re.search("-name$", prop["Name"]), table_props))
  column_names = [prop["Value"] for prop in table_col_name_props]
    
  table['rows'].append(column_names)
  
  # Grab Row Info
  table_row_metadata = table_data[1]["Properties"]
  for data in table_row_metadata:
    table['rows'].append(parse_row(data, column_types))

  return table

def get_rows (table):
  if isinstance(table, dict):
    return table['rows']
  else:
    return table

# Take either the table dictionary from a parsed table or a 2d array of rows
#
# The 2d array passed in or the 'rows' value of the dict should be formatted as follows.
# The first row has the table's type info
# The second row has the table's header labels
# The first column has the row labels
def create_table(table_id, table):
  rows = get_rows(table)
  column_types = rows[0]
  column_headers = rows[1]
  column_count = len(column_types) - 1
  
  table_props = [
    {"Name": "rowCount", "Value": (len(rows) - 2)},
    {"Name": "columnCount", "Value": column_count}
  ]
  
  for c_idx in range(1, column_count+1):
    table_props.append({ "Name": "-".join(['0', str(c_idx), "name"]), "Value": column_headers[c_idx] })
    table_props.append({ "Name": "-".join(['0', str(c_idx), "type"]), "Value": column_types[c_idx] })

  table_data = []
  for idx, row in enumerate(rows[2:], start=2):
    table_data.append({ "Name": str(idx - 1), "Value": unparse_row(row)})
    
  return {
    "Children": [
      {
        "Children": [],
        "Name": table_id + "_headers",
        "Properties": table_props
      },
      {
        "Children": [],
        "Name": table_id,
        "Properties": table_data
      }
    ],
    "Name": "",
    "Properties": []
  }

def table_cell_value (table, row, col):
  rows = get_rows(table)
  return rows[row][col + 1]
  
def table_col_count (table):
  rows = get_rows(table)
  return len(rows[0]) - 1

def table_col_number (table, label):
  rows = get_rows(table)
  return rows[1].index(label)

def table_col_sum (table, col, start, end):
  rows = get_rows(table)
  cols = [row[col] for row in rows[(start + 1):(end + 1)]]
  
  if (row[0][col] == 3):
    return reduce(lambda a,b : float(a)+float(b), cols)
  else:
    return reduce(lambda a,b : int(a)+int(b), cols)

def table_merge_values (table, axis, index, start, end, delimiter):
  rows = get_rows(table)
  if axis == 'row':
    source_values = rows[index + 1][start:end]
  elif axis == 'col':
    source_values = [row[index] for row in rows[(start + 1):(end + 1)]]
  return delimiter.join(source_values)
  
def table_row_count (table):
  rows = get_rows(table)
  return len(rows) - 2
                     
def table_row_number (table, label):
  rows = get_rows(table)
  col_labels = [row[0] for row in rows[2:]]                   
  return col_labels.index(label) + 1

def table_search (table, key, axis, index, start, end, checktype):
  rows = get_rows(table)

  if checktype == 'exact':
    matcher = lambda a : a == key
  elif checktype == 'notexact':
    matcher = lambda a : a != key

  search_reversed = end < start
  if search_reversed:
    range_start = end
    range_end = start
  else:
    range_start = start
    range_end = end
      
  if axis == 'row':
    search_range = rows[index + 1][range_start:range_end]
  elif axis == 'col':
    range_start = range_start + 1
    range_end = range_end + 1
    search_range = [row[index + 1] for row in rows[range_start:range_end]]
  
  if search_reversed:
    search_range.reverse()
  
  try:
    match_index = -1
    for i,v in enumerate(search_range):
      if (matcher(v) and match_index == -1):
        match_index = i
        break

    # (match_index, value) = next(i for i,v in enumerate(search_range) if matcher(v))
  finally:
    print('oops')
  
  if match_index > -1:
    if search_reversed:
      return end - match_index
    else:
      return match_index + start
  else:
    return 0
