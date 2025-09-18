

# import sys
# import os
# import re
# from datetime import datetime
# from collections import Counter

# import numpy as np
# import pandas as pd

# from PIL import Image

# # Optional libraries: import with guards
# try:
#     import fitz  # PyMuPDF
#     PYMUPDF_AVAILABLE = True
# except Exception:
#     PYMUPDF_AVAILABLE = False

# try:
#     import pdfplumber
#     PDFPLUMBER_AVAILABLE = True
# except Exception:
#     PDFPLUMBER_AVAILABLE = False

# try:
#     import camelot
#     CAMELot_AVAILABLE = True
# except Exception:
#     CAMELot_AVAILABLE = False

# # Optional OpenCV (not strictly required here but useful)
# try:
#     import cv2
#     OPENCV_AVAILABLE = True
# except Exception:
#     OPENCV_AVAILABLE = False








# # ---------------- Color normalization & utilities ----------------

# GREEN_TARGET = (115, 145, 100)
# YELLOW_TARGET = (255, 205, 65)
# COLOR_TOLERANCE = 50.0  # Increased tolerance for better yellow detection


# def color_distance(c1, c2):
#     return sum((a - b) ** 2 for a, b in zip(c1, c2)) ** 0.5


# def normalize_color_tuple(rgb_tuple):
#     """Return exact target tuple if rgb_tuple is close to a target color."""
#     try:
#         if rgb_tuple is None:
#             return None
#         # If it's already a string like 'RGB(...)', try to parse
#         if isinstance(rgb_tuple, str):
#             m = re.search(r'(\d+)\s*,\s*(\d+)\s*,\s*(\d+)', rgb_tuple)
#             if m:
#                 rgb_tuple = (int(m.group(1)), int(m.group(2)), int(m.group(3)))
#             else:
#                 return None
#         r, g, b = int(rgb_tuple[0]), int(rgb_tuple[1]), int(rgb_tuple[2])
#         cand = (r, g, b)

#         # ✅ Special case: map RGB(211,211,211) to Yellow
#         if cand == (211, 211, 211):
#             return YELLOW_TARGET
        
#         # Check yellow first with more flexible matching
#         yellow_distance = color_distance(cand, YELLOW_TARGET)
#         green_distance = color_distance(cand, GREEN_TARGET)
        
#         if yellow_distance <= COLOR_TOLERANCE:
#             return YELLOW_TARGET
#         if green_distance <= COLOR_TOLERANCE:
#             return GREEN_TARGET
            
#         # Additional yellow detection for common yellow variations
#         if r > 200 and g > 150 and b < 120 and (r + g) > 2.5 * b:
#             return YELLOW_TARGET
        
#         return (r, g, b)
#     except Exception:
#         return None


# def rgb_to_string(rgb):
#     if not rgb or not isinstance(rgb, (tuple, list)) or len(rgb) < 3:
#         return 'Unknown'
#     return f"RGB({int(rgb[0])},{int(rgb[1])},{int(rgb[2])})"


# def rgb_to_color_name(rgb_string):
#     """Convert RGB string to human-readable color name."""
#     if not rgb_string or rgb_string in ['Unknown', 'N/A']:
#         return 'Unknown'
    
#     # Extract RGB values from string like "RGB(255,205,65)"
#     match = re.search(r'RGB\((\d+),(\d+),(\d+)\)', rgb_string)
#     if not match:
#         return 'Unknown'
    
#     try:
#         r, g, b = int(match.group(1)), int(match.group(2)), int(match.group(3))
#         rgb_tuple = (r, g, b)

#         # ✅ Special case: RGB(211,211,211) → Yellow
#         if rgb_tuple == (211, 211, 211):
#             return 'Yellow'
        
#         # Check if it matches our target colors first
#         if color_distance(rgb_tuple, GREEN_TARGET) <= COLOR_TOLERANCE:
#             return 'Green'
#         elif color_distance(rgb_tuple, YELLOW_TARGET) <= COLOR_TOLERANCE:
#             return 'Yellow'
        
#         # Additional yellow detection logic
#         if r > 200 and g > 150 and b < 120 and (r + g) > 2.5 * b:
#             return 'Yellow'
        
#         # Other heuristics
#         if r > 200 and g > 200 and b > 200:
#             return 'Gray'  # ✅ Change White/Light Gray → Gray
#         elif r < 100 and g < 100 and b < 100:
#             return 'Gray'  # ✅ Change Black/Dark Gray → Gray
#         elif r > g and r > b and r > 150:
#             return 'Red'
#         elif g > r and g > b and g > 150:
#             return 'Green'
#         elif b > r and b > g and b > 150:
#             return 'Gray'  # ✅ Change Blue → Gray
#         elif r > 150 and g > 150 and b < 100:
#             return 'Yellow'
#         elif abs(r - g) < 30 and abs(g - b) < 30 and abs(r - b) < 30:
#             return 'Gray' if r > 150 else 'Gray'  # Normalize all light gray shades to 'Gray'
#         else:
#             return 'Other'
#     except Exception:
#         return 'Unknown'











# # ---------------- Text/shape based color extraction (PyMuPDF) ----------------

# def extract_colors_advanced_text_analysis(pdf_path):
#     """
#     Use PyMuPDF to extract text color and background shape fill colors that overlap numeric text.
#     Returns dict mapping unique key -> color info dict.
#     """
#     colors_info = {}
#     if not PYMUPDF_AVAILABLE:
#         print("PyMuPDF not available: skipping advanced text/shape color extraction.")
#         return colors_info

#     try:
#         doc = fitz.open(pdf_path)
#         for page_num in range(len(doc)):
#             page = doc[page_num]
#             text_dict = page.get_text("dict")

#             # collect spans with bbox
#             text_positions = {}
#             for block in text_dict.get("blocks", []):
#                 if "lines" not in block:
#                     continue
#                 for line in block["lines"]:
#                     for span in line["spans"]:
#                         text = span.get("text", "").strip()
#                         if not text or not re.search(r'\d+\.?\d*', text):
#                             continue
#                         bbox = span.get("bbox", None)
#                         color_val = span.get("color", None)  # could be int or tuple
                        
#                         # Create unique key with page, position, and text
#                         if bbox:
#                             x0, y0 = bbox[0], bbox[1]
#                             position_key = f"p{page_num}_{int(x0)}_{int(y0)}_{text}"
#                         else:
#                             position_key = f"p{page_num}_nopos_{text}"
                        
#                         # Try parse color_val into RGB
#                         rgb = None
#                         try:
#                             if isinstance(color_val, int):
#                                 r = (color_val >> 16) & 255
#                                 g = (color_val >> 8) & 255
#                                 b = color_val & 255
#                                 rgb = (r, g, b)
#                             elif isinstance(color_val, (list, tuple)) and len(color_val) >= 3:
#                                 rgb = tuple(int(255 * float(x)) for x in color_val[:3])
#                         except:
#                             rgb = None

#                         if rgb:
#                             rgb_norm = normalize_color_tuple(rgb)
#                             colors_info[position_key] = {
#                                 "method": "text_color",
#                                 "dominant_color": rgb_norm,
#                                 "rgb_string": rgb_to_string(rgb_norm),
#                                 "confidence": 1.0,
#                                 "page": page_num,
#                                 "text": text,
#                                 "bbox": bbox
#                             }
#                         if bbox:
#                             text_positions[position_key] = bbox

#             # Extract drawings/shapes and try match rectangles to text bbox
#             try:
#                 drawings = page.get_drawings()
#                 for drawing in drawings:
#                     # drawing.get('fill') may be tuple in 0..1 floats or None
#                     fill = drawing.get("fill", None)
#                     if not fill:
#                         continue
#                     # convert fill to 0..255 ints if necessary
#                     try:
#                         if isinstance(fill, (list, tuple)) and len(fill) >= 3:
#                             r = int(max(0, min(255, round(fill[0] * 255))))
#                             g = int(max(0, min(255, round(fill[1] * 255))))
#                             b = int(max(0, min(255, round(fill[2] * 255))))
#                             fill_rgb = (r, g, b)
#                         elif isinstance(fill, int):
#                             r = (fill >> 16) & 255
#                             g = (fill >> 8) & 255
#                             b = fill & 255
#                             fill_rgb = (r, g, b)
#                         else:
#                             continue
#                     except Exception:
#                         continue

#                     # check items for rectangles ('re')
#                     for item in drawing.get("items", []):
#                         if not item:
#                             continue
#                         if item[0] == "re":
#                             rect_coords = item[1]
#                             try:
#                                 rect = fitz.Rect(rect_coords)
#                             except Exception:
#                                 continue
#                             # compare with text positions
#                             for position_key, bbox in list(text_positions.items()):
#                                 text_rect = fitz.Rect(bbox)
#                                 if rect.intersects(text_rect):
#                                     normalized = normalize_color_tuple(fill_rgb)
#                                     # Update existing entry or create new one
#                                     if position_key in colors_info:
#                                         colors_info[position_key].update({
#                                             "method": "background_shape",
#                                             "dominant_color": normalized,
#                                             "rgb_string": rgb_to_string(normalized),
#                                             "confidence": 0.9
#                                         })
#                                     else:
#                                         # Extract text from position_key for new entries
#                                         text_part = position_key.split('_')[-1]
#                                         colors_info[position_key] = {
#                                             "method": "background_shape",
#                                             "dominant_color": normalized,
#                                             "rgb_string": rgb_to_string(normalized),
#                                             "confidence": 0.9,
#                                             "page": page_num,
#                                             "text": text_part,
#                                             "bbox": bbox
#                                         }
#             except Exception:
#                 # drawing extraction may fail on complex PDFs; ignore and continue
#                 pass

#         doc.close()
#     except Exception as e:
#         print(f"extract_colors_advanced_text_analysis error: {e}")
#     return colors_info


# # ---------------- Data cleaning + threshold helpers ----------------

# def clean_value(value):
#     """Return float if parseable, else None. Treat NA variations as None."""
#     if value is None:
#         return None
#     if isinstance(value, (int, float)):
#         return float(value)
#     s = str(value).strip()
#     if s == "":
#         return None
#     if s.lower() in {"n/a", "na", "n/a*", "–––", "—", "-"}:
#         return None
#     # Remove commas
#     s_norm = s.replace(",", "")
#     # Remove trailing % if present (we will interpret percentages as numeric value)
#     is_percent = s_norm.endswith("%")
#     if is_percent:
#         s_norm = s_norm[:-1].strip()
#     # Handle formats like 12/1,000 or '/1,000'
#     match = re.search(r'(\d+\.?\d*)\s*(?:/|per)\s*1,?000', s_norm)
#     if match:
#         try:
#             return float(match.group(1))
#         except:
#             return None
#     # Generic number
#     match = re.search(r'(\d+(\.\d+)?)', s_norm)
#     if match:
#         try:
#             val = float(match.group(1))
#             # If original had %, keep the numeric form (e.g., 95.5 -> 95.5)
#             return val
#         except:
#             return None
#     return None


# def parse_threshold(threshold_str):
#     """
#     Return only the operator and numerical value, removing % and other symbols.
#     Example: '≥ 50.00%' -> '≥ 50.00'
#     If cannot parse or is empty, returns None
#     """
#     if not threshold_str:
#         return None
#     s = str(threshold_str).strip()
#     if s.lower() in {"n/a", "na", "", "—", "–––"}:
#         return None
    
#     # Extract operator and number, removing % and other symbols
#     if re.search(r'[≥≤>=<=]', s) and re.search(r'\d+(\.\d+)?', s):
#         # Normalize operators
#         s = s.replace(">=", "≥").replace("<=", "≤")
        
#         # Extract operator
#         op = None
#         if "≥" in s:
#             op = "≥"
#         elif "≤" in s:
#             op = "≤"
        
#         # Extract number (remove % and other non-numeric characters)
#         number_match = re.search(r'(\d+(\.\d+)?)', s)
#         if op and number_match:
#             value = number_match.group(1)
#             return f"{op} {value}"
    
#     return None


# def extract_threshold_parts(threshold_str):
#     """
#     Extract operator and value from threshold string for comparison purposes.
#     Example: '≥ 50.00%' -> ('≥', 50.00)
#     """
#     if not threshold_str:
#         return None, None
#     s = str(threshold_str).strip()
#     if s.lower() in {"n/a", "na", "", "—", "–––"}:
#         return None, None

#     # Normalize common ascii variants
#     s = s.replace(">=", "≥").replace("<=", "≤")
#     # find operator
#     op = None
#     if "≥" in s:
#         op = "≥"
#     elif "≤" in s:
#         op = "≤"
#     elif ">=" in s:
#         op = "≥"
#     elif "<=" in s:
#         op = "≤"

#     # Extract number
#     number_match = re.search(r'(\d+(\.\d+)?)', s)
#     if not number_match:
#         return op, None
#     try:
#         val = float(number_match.group(1))
#         return op, val
#     except:
#         return op, None


# def check_performance(performance, operator, threshold):
#     """Return True/False if comparison holds, or None if cannot decide."""
#     if performance is None or operator is None or threshold is None:
#         return None
#     try:
#         perf = float(performance)
#         thr = float(threshold)
#         if operator == '≤':
#             return perf <= thr
#         if operator == '≥':
#             return perf >= thr
#         # fallback: if unknown operator, return None
#         return None
#     except Exception:
#         return None


# def format_number(value):
#     """Format numbers as string with 2 decimal places, return 'N/A' for None."""
#     if value is None:
#         return 'N/A'
#     try:
#         # preserve integer display if it's an integer (optional)
#         v = float(value)
#         return f"{v:.2f}"
#     except:
#         return str(value)


# # ---------------- Table analysis ----------------

# def determine_cell_color(text_value, colors_info, current_page=None, text_bbox=None, current_section=""):
#     """Given a text cell (performance string), find the best matching color from colors_info using page, position, and section context."""
#     if text_value is None:
#         return 'N/A'
#     text_str = str(text_value).strip()
#     if text_str == "" or text_str.lower() in {"n/a", "na", "n/a*"}:
#         return 'N/A'

#     # Enhanced matching for SUPPLEMENTAL eCQM and INFORMATIONAL MEASURES sections
#     current_section_upper = current_section.upper() if current_section else ""
#     is_supplemental_or_informational = "SUPPLEMENTAL" in current_section_upper or "INFORMATIONAL" in current_section_upper

#     # PRIORITY FIX: Check for cell background colors first (from image analysis)
#     if current_page is not None:
#         # Look for cell background matches first
#         cell_bg_key = f"page_{current_page}_cell_bg_{text_str}"
#         for key, info in colors_info.items():
#             if cell_bg_key in key and info.get("type") == "cell_background":
#                 bg_color = info.get("background_color")
#                 if bg_color and len(bg_color) >= 3:
#                     print(f"        🎯 Page {current_page}: Found cell background for '{text_str}' -> RGB{bg_color}")
#                     return rgb_to_string(bg_color)
        
#         # Also check for exact text matches in cell backgrounds
#         for key, info in colors_info.items():
#             if f"page_{current_page}" in key and info.get("type") == "cell_background":
#                 stored_text = info.get("text", "")
#                 if stored_text == text_str:
#                     bg_color = info.get("background_color")
#                     if bg_color and len(bg_color) >= 3:
#                         print(f"        📍 Page {current_page}: Text match cell background for '{text_str}' -> RGB{bg_color}")
#                         return rgb_to_string(bg_color)

#     # If we have page information, prioritize matches from the same page
#     if current_page is not None:
#         page_matches = []
#         other_page_matches = []
        
#         for key, info in colors_info.items():
#             if key.startswith(f"p{current_page}_"):
#                 # Same page match
#                 stored_text = info.get("text", "")
#                 if text_str == stored_text or text_str in key:
#                     page_matches.append((key, info))
#                 # For supplemental/informational sections, also try partial matches
#                 elif is_supplemental_or_informational and stored_text and (text_str in stored_text or stored_text in text_str):
#                     page_matches.append((key, info))
#             else:
#                 # Different page match
#                 stored_text = info.get("text", "")
#                 if text_str == stored_text or text_str in key:
#                     other_page_matches.append((key, info))
#                 # For supplemental/informational sections, also try partial matches
#                 elif is_supplemental_or_informational and stored_text and (text_str in stored_text or stored_text in text_str):
#                     other_page_matches.append((key, info))
        
#         # Prioritize exact page matches first
#         if page_matches:
#             # If we have bbox information, try to find closest position match
#             if text_bbox is not None:
#                 x0, y0 = int(text_bbox[0]), int(text_bbox[1])
#                 best_match = None
#                 min_distance = float('inf')
                
#                 for key, info in page_matches:
#                     try:
#                         key_parts = key.split('_')
#                         if len(key_parts) >= 4:
#                             key_x, key_y = int(key_parts[1]), int(key_parts[2])
#                             distance = abs(key_x - x0) + abs(key_y - y0)
#                             if distance < min_distance:
#                                 min_distance = distance
#                                 best_match = (key, info)
#                     except:
#                         continue
                
#                 if best_match:
#                     _, info = best_match
#                     dom = info.get("dominant_color")
#                     dom_norm = normalize_color_tuple(dom)
#                     if dom_norm:
#                         return rgb_to_string(dom_norm)
#                     return info.get("rgb_string", "Unknown")
            
#             # If no bbox or no close position match, use first page match
#             key, info = page_matches[0]
#             dom = info.get("dominant_color")
#             dom_norm = normalize_color_tuple(dom)
#             if dom_norm:
#                 return rgb_to_string(dom_norm)
#             return info.get("rgb_string", "Unknown")
        
#         # If no page matches but we have other page matches, use them as fallback
#         elif other_page_matches:
#             key, info = other_page_matches[0]
#             dom = info.get("dominant_color")
#             dom_norm = normalize_color_tuple(dom)
#             if dom_norm:
#                 return rgb_to_string(dom_norm)
#             return info.get("rgb_string", "Unknown")

#     # Enhanced fallback matching for supplemental/informational sections
#     if is_supplemental_or_informational:
#         # Try more flexible matching for these sections
#         for key, info in colors_info.items():
#             stored_text = info.get("text", "")
#             if stored_text:
#                 # Try exact match first
#                 if text_str == stored_text:
#                     dom = info.get("dominant_color")
#                     dom_norm = normalize_color_tuple(dom)
#                     if dom_norm:
#                         return rgb_to_string(dom_norm)
#                     return info.get("rgb_string", "Unknown")
#                 # Try substring matches
#                 elif text_str in stored_text or stored_text in text_str:
#                     dom = info.get("dominant_color")
#                     dom_norm = normalize_color_tuple(dom)
#                     if dom_norm:
#                         return rgb_to_string(dom_norm)
#                     return info.get("rgb_string", "Unknown")

#     # Fallback: Direct text match (old behavior)
#     for key, info in colors_info.items():
#         if text_str in key or key.endswith(f"_{text_str}"):
#             dom = info.get("dominant_color")
#             dom_norm = normalize_color_tuple(dom)
#             if dom_norm:
#                 return rgb_to_string(dom_norm)
#             return info.get("rgb_string", "Unknown")

#     # Final fallback: Partial match
#     for key, info in colors_info.items():
#         stored_text = info.get("text", "")
#         if stored_text and (text_str in stored_text or stored_text in text_str):
#             dom = info.get("dominant_color")
#             dom_norm = normalize_color_tuple(dom)
#             if dom_norm:
#                 return rgb_to_string(dom_norm)
#             return info.get("rgb_string", "Unknown")

#     return 'Unknown'



# def clean_measure_name(measure_str):
#     """Clean measure name text and remove unwanted symbols (?, %, &, /, \) after sentence ends."""
#     if not measure_str or not isinstance(measure_str, str):
#         return measure_str
#     s = measure_str.strip()

#     # Remove numeric parts, thresholds, trailing parentheses
#     s = re.sub(r'\s*[≥≤]\s*\d+\.?\d*%?', '', s)
#     s = re.sub(r'\s*\(\s*[\d\.,%/\\]+\s*\)\s*', '', s)
#     s = re.sub(r'\s*\d+\.?\d*%?', '', s)
#     s = re.sub(r'\s{2,}', ' ', s)

#     # Remove unwanted symbols (?, %, &, /, \) **after the main text**
#     # Keep letters, numbers, spaces, comma, period, hyphen
#     s = re.sub(r'[?%&/\\]+', '', s)

#     return s.strip()



# def analyze_table(df, current_section="", colors_info=None, global_measure_tracker=None, table_page=None):
#     # DEBUG: Special focus on page 5 to see why ADULT HEALTH and BEHAVIORAL HEALTH are missing
#     if table_page == 5:
#         print(f"\n🔍 DEBUG PAGE 5 - Table shape: {df.shape}")
#         print(f"📋 Starting section: '{current_section}'")
#         print(f"📋 Table content preview:")
#         for i, (_, row) in enumerate(df.iterrows()):
#             row_text = ' '.join([str(cell) for cell in row if str(cell).strip() and str(cell) != 'nan'])
#             if row_text.strip():
#                 print(f"  Row {i+1}: {row_text[:120]}...")
#             if i >= 30:  # Show more rows to see ADULT HEALTH and BEHAVIORAL HEALTH
#                 print(f"  ... (showing first 30 rows of {len(df)} total)")
#                 break
#     """
#     df : pandas.DataFrame (from camelot.table.df)
#     colors_info : dict from extraction functions mapping unique keys -> color info
#     global_measure_tracker : dict to track measure names across tables
#     table_page : int, page number of the current table
#     Returns: (list of result dicts, updated current_section, updated global_measure_tracker)
#     """
#     results = []
#     if colors_info is None:
#         colors_info = {}
#     if global_measure_tracker is None:
#         global_measure_tracker = {'current_measure': ''}

#     # iterate rows
#     for idx in range(len(df)):
#         row = df.iloc[idx].astype(str).fillna('').values.tolist()
#         row_str = " ".join(row).strip()

#         # skip empty rows or rows with mostly empty cells
#         if not row_str or len([cell for cell in row if cell.strip() != '']) < 2:
#             continue

#         # Detect section header heuristics - preserve as current_section
#         up = row_str.upper()
        
#         # More flexible section detection - check each section individually
#         section_detected = False
#         if "WOMEN'S HEALTH" in up:
#             current_section = "WOMEN'S HEALTH"
#             section_detected = True
#         elif "ADULT HEALTH" in up:
#             current_section = "ADULT HEALTH"
#             section_detected = True
#         elif "BEHAVIORAL HEALTH" in up:
#             current_section = "BEHAVIORAL HEALTH"
#             section_detected = True
#         elif "PEDIATRIC HEALTH" in up:
#             current_section = "PEDIATRIC HEALTH"
#             section_detected = True
#         elif "EFFICIENCY" in up and "YOUR" in up and "PERFORMANCE" in up:
#             current_section = "EFFICIENCY_SKIP"
#             section_detected = True
#         elif "SUPPLEMENTAL" in up:
#             current_section = row_str
#             section_detected = True
#         elif "EFFICIENCY" in up:
#             current_section = row_str
#             section_detected = True
        
#         if section_detected:
#             if table_page == 5:  # DEBUG for page 5
#                 print(f"🔍 DEBUG: Found section '{current_section}' in row {idx+1}: {row_str[:80]}...")
#             # Also debug section detection for Adult Health and Behavioral Health specifically
#             if "ADULT HEALTH" in current_section or "BEHAVIORAL HEALTH" in current_section:
#                 print(f"🎯 FOUND SECTION: '{current_section}' on page {table_page}, row {idx+1}: {row_str[:80]}...")
#             continue

#         # Skip all rows in the specific EFFICIENCY section to be filtered
#         if current_section == "EFFICIENCY_SKIP":
#             continue

#         # Improved measure name detection
#         has_measure_keywords = any(word in row_str for word in ["HEDIS", "Rate", "Assessment", "Screening", "Test", "Measure"])
#         has_no_thresholds = not any(op in row_str for op in ["≥", "≤", ">=", "<="])
#         has_descriptive_text = len([word for word in row_str.split() if word.isalpha() and len(word) > 2]) >= 2
        
#         # Check if this row looks like a measure name
#         if (has_measure_keywords or has_descriptive_text) and has_no_thresholds:
#             measure_candidate = clean_measure_name(row_str)
#             if measure_candidate and len(measure_candidate) > 10:  # Require meaningful length
#                 global_measure_tracker['current_measure'] = measure_candidate
#                 continue

#         # Find threshold cells (containing ≥ or ≤ or >= <=) and a numeric performance cell
#         threshold_cells = [c for c in row if re.search(r'[≥≤>=<=]', c)]
#         numeric_cells = [c for c in row if re.search(r'\d+(\.\d+)?', c) and not re.search(r'[≥≤>=<=]', c)]

#         # DEBUG: Show what section we're processing data for on page 5
#         if table_page == 5 and len(threshold_cells) >= 1 and len(numeric_cells) >= 1:
#             print(f"        🔍 DEBUG: Section '{current_section}' processing row {idx+1} with {len(threshold_cells)} thresholds, {len(numeric_cells)} numeric values")
#             print(f"            Row content: {row_str[:100]}...")

#         # Only process rows that have performance data (at least 2 thresholds + 1 numeric)
#         if len(threshold_cells) >= 2 and len(numeric_cells) >= 1:
#             # Keep thresholds as complete strings
#             thresh_2024 = parse_threshold(threshold_cells[0])
#             thresh_2025 = parse_threshold(threshold_cells[1])
            
#             # Select the most likely performance value (prefer rightmost numeric cell)
#             perf_val_raw = numeric_cells[-1] if numeric_cells else None
            
#             # Skip if performance value looks like a year or other non-performance number
#             if perf_val_raw and re.match(r'^20\d{2}$', perf_val_raw.strip()):
#                 continue

#             perf_clean = clean_value(perf_val_raw)
            
#             # Extract operator and value for comparison (but keep full string for display)
#             op2024, val2024 = extract_threshold_parts(thresh_2024)
#             op2025, val2025 = extract_threshold_parts(thresh_2025)

#             # Only proceed if we have valid performance and threshold data
#             if perf_clean is None or op2025 is None or val2025 is None:
#                 continue

#             meets2025 = check_performance(perf_clean, op2025, val2025)

#             # Try to get approximate bbox for the performance cell (rough estimation based on table position)
#             # This is an approximation since camelot doesn't give exact text positions
#             estimated_bbox = None
#             if table_page is not None:
#                 # Rough estimation - you might need to adjust these values based on your PDF layout
#                 row_height = 20  # estimated row height in points
#                 col_width = 100  # estimated column width in points
#                 perf_col_index = len(row) - 1  # assuming performance is in last column
#                 estimated_x = perf_col_index * col_width
#                 estimated_y = idx * row_height
#                 estimated_bbox = (estimated_x, estimated_y, estimated_x + col_width, estimated_y + row_height)

#             # Determine extracted color for the perf cell string with page context
#             extracted_color = determine_cell_color(perf_val_raw, colors_info, table_page, estimated_bbox, current_section)
            
#             # Determine expected color
#             expected_rgb_tuple = GREEN_TARGET if meets2025 else YELLOW_TARGET
#             expected_color_str = f"{rgb_to_string(expected_rgb_tuple)} - {'Green' if meets2025 else 'Yellow'}"

#             # Colors match check: exact match on RGB strings (if extracted_color is RGB)
#             colors_match = False
#             if isinstance(extracted_color, str) and extracted_color.startswith("RGB"):
#                 expected_rgb_only = rgb_to_string(expected_rgb_tuple)
#                 colors_match = extracted_color == expected_rgb_only

#             # Use global measure tracker for consistent measure names
#             measure_name = global_measure_tracker.get('current_measure', 'Unknown Measure')

#             # Get actual color name based on RGB
#             actual_color_name = rgb_to_color_name(extracted_color)

#             result = {
#                 "Section": current_section,
#                 "Measure Name": measure_name,
#                 "Performance Value": format_number(perf_clean),
#                 "PDF Cell Color": extracted_color,
#                 "Actual Color": actual_color_name,
#                 "Page": table_page if table_page is not None else 'Unknown',
#                 "Threshold 2024": thresh_2024 if thresh_2024 else 'N/A',
#                 "Threshold 2025": thresh_2025 if thresh_2025 else 'N/A',
#                 "Meets 2025": "N/A" if meets2025 is None else (str(meets2025)),
#                 "Expected Color": expected_color_str,
#                 "Colors Match": colors_match,
#                 # "Color Analysis": f"PDF: {extracted_color}, Expected: {expected_color_str}"
#             }
#             results.append(result)

#     return results, current_section, global_measure_tracker


# # ---------------- Main analyzer ----------------

# def analyze_pdf(pdf_path):
#     """Top-level orchestration: extract colors, extract tables, analyze and export CSV."""
#     print(f"Starting analysis for: {pdf_path}")
#     if not os.path.exists(pdf_path):
#         print("PDF file not found:", pdf_path)
#         return

#     print("Phase 1: extracting text & shape based colors (if available)...")
#     text_colors = extract_colors_advanced_text_analysis(pdf_path)
#     print(f"Text/shape colors found: {len(text_colors)}")

#     all_colors = text_colors.copy()

#     if PYMUPDF_AVAILABLE:
#         try:
#             doc = fitz.open(pdf_path)
#             total_pages = len(doc)
#             doc.close()
#         except Exception:
#             total_pages = 0

#         print("Phase 2: image-based color extraction (pages -> pixels)...")
#         for p in range(total_pages):
#             print(f"  Page {p+1}/{total_pages} ...", end="")
#             try:
#                 page_colors = extract_colors_from_pdf_image(pdf_path, page_num=p, dpi=200)
#                 # Merge giving priority to higher confidence items (image > text_color)
#                 for k, v in page_colors.items():
#                     if k not in all_colors or v.get("confidence", 0) > all_colors.get(k, {}).get("confidence", 0):
#                         all_colors[k] = v
#                 print(f" found {len(page_colors)}")
#             except Exception as e:
#                 print(" error:", e)
#         print(f"Total distinct numeric elements with color info: {len(all_colors)}")
#     else:
#         print("PyMuPDF not available; skipping page image analysis.")

#     # Phase 3: Extract tables using camelot (if available)
#     if not CAMELot_AVAILABLE:
#         print("Camelot not available. Install camelot-py[cv] to extract tables (pip).")
#         print("If you have already installed it, ensure ghostscript/poppler are on PATH.")
#         return

#     print("Phase 3: extracting tables with Camelot (lattice + stream)...")
#     try:
#         tables_lattice = camelot.read_pdf(pdf_path, pages='all', flavor='lattice')
#         tables_stream = camelot.read_pdf(pdf_path, pages='all', flavor='stream')
#         print(f"Found {len(tables_lattice)} lattice tables and {len(tables_stream)} stream tables.")
#     except Exception as e:
#         print("Camelot table extraction failed:", e)
#         return

#     print("Phase 4: analyzing tables and matching colors...")
#     all_results = []
#     current_section = ""
#     global_measure_tracker = {'current_measure': ''}
    
#     # Process ALL lattice tables (not just first one per page)
#     for i, t in enumerate(tables_lattice):
#         try:
#             print(f"  Processing lattice table {i+1}/{len(tables_lattice)} (page {t.page})...")
#             res, current_section, global_measure_tracker = analyze_table(
#                 t.df, 
#                 current_section=current_section, 
#                 colors_info=all_colors,
#                 global_measure_tracker=global_measure_tracker,
#                 table_page=t.page
#             )
#             if res:
#                 all_results.extend(res)
#         except Exception as e:
#             print(f"Error analyzing lattice table {i+1}: {e}")

#     # If too few results, also try stream tables
#     if len(all_results) < 5:
#         print("Low results from lattice tables, trying stream tables...")
#         for i, t in enumerate(tables_stream):
#             try:
#                 print(f"  Processing stream table {i+1}/{len(tables_stream)} (page {t.page})...")
#                 res, current_section, global_measure_tracker = analyze_table(
#                     t.df, 
#                     current_section=current_section, 
#                     colors_info=all_colors,
#                     global_measure_tracker=global_measure_tracker,
#                     table_page=t.page
#                 )
#                 if res:
#                     # dedupe by measure + perf (but allow different sections)
#                     for r in res:
#                         is_duplicate = any((
#                             existing['Measure Name'] == r['Measure Name'] and 
#                             existing['Performance Value'] == r['Performance Value'] and
#                             existing['Section'] == r['Section']
#                         ) for existing in all_results)
#                         if not is_duplicate:
#                             all_results.append(r)
#             except Exception as e:
#                 print(f"Error analyzing stream table {i+1}: {e}")

#     # Save results
#     if all_results:
#         df_out = pd.DataFrame(all_results)
#         timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
#         output_file = f"performance_analysis_with_colors_{timestamp}.csv"
#         df_out.to_csv(output_file, index=False)
#         print(f"Analysis complete. Results saved to: {output_file}")
#         print(f"Total performance metrics extracted: {len(all_results)}")
        
#         # summary 
#         try:
#             counts = df_out['PDF Cell Color'].value_counts()
#             print("\nDetected colors summary (top):")
#             for color, cnt in counts.head(10).items():
#                 print(f"  {color}: {cnt}")
                
#             # Also show actual color names summary
#             actual_counts = df_out['Actual Color'].value_counts()
#             print("\nActual color names summary:")
#             for color, cnt in actual_counts.items():
#                 print(f"  {color}: {cnt}")
#         except Exception:
#             pass
#     else:
#         print("No performance metric rows were found in extracted tables.")





     


# # ---------------- CLI entry ----------------

# if __name__ == "__main__":
#     if len(sys.argv) > 1:
#         pdf_file = sys.argv[1]
#     else:
#         pdf_file = "report.pdf"
#     analyze_pdf(pdf_file)
































import sys
import os
import re
from datetime import datetime
from collections import Counter

import numpy as np
import pandas as pd

from PIL import Image

# Optional libraries: import with guards
try:
    import fitz  # PyMuPDF
    PYMUPDF_AVAILABLE = True
except Exception:
    PYMUPDF_AVAILABLE = False

try:
    import pdfplumber
    PDFPLUMBER_AVAILABLE = True
except Exception:
    PDFPLUMBER_AVAILABLE = False

try:
    import camelot
    CAMELot_AVAILABLE = True
except Exception:
    CAMELot_AVAILABLE = False

# Optional OpenCV (not strictly required here but useful)
try:
    import cv2
    OPENCV_AVAILABLE = True
except Exception:
    OPENCV_AVAILABLE = False








# ---------------- Color normalization & utilities ----------------

GREEN_TARGET = (115, 145, 100)
YELLOW_TARGET = (255, 205, 65)
COLOR_TOLERANCE = 50.0  # Increased tolerance for better yellow detection


def color_distance(c1, c2):
    return sum((a - b) ** 2 for a, b in zip(c1, c2)) ** 0.5


def normalize_color_tuple(rgb_tuple):
    """Return exact target tuple if rgb_tuple is close to a target color."""
    try:
        if rgb_tuple is None:
            return None
        # If it's already a string like 'RGB(...)', try to parse
        if isinstance(rgb_tuple, str):
            m = re.search(r'(\d+)\s*,\s*(\d+)\s*,\s*(\d+)', rgb_tuple)
            if m:
                rgb_tuple = (int(m.group(1)), int(m.group(2)), int(m.group(3)))
            else:
                return None
        r, g, b = int(rgb_tuple[0]), int(rgb_tuple[1]), int(rgb_tuple[2])
        cand = (r, g, b)

        # ✅ Special case: map RGB(211,211,211) to Yellow
        if cand == (211, 211, 211):
            return YELLOW_TARGET
        
        # Check yellow first with more flexible matching
        yellow_distance = color_distance(cand, YELLOW_TARGET)
        green_distance = color_distance(cand, GREEN_TARGET)
        
        if yellow_distance <= COLOR_TOLERANCE:
            return YELLOW_TARGET
        if green_distance <= COLOR_TOLERANCE:
            return GREEN_TARGET
            
        # Additional yellow detection for common yellow variations
        if r > 200 and g > 150 and b < 120 and (r + g) > 2.5 * b:
            return YELLOW_TARGET
        
        return (r, g, b)
    except Exception:
        return None


def rgb_to_string(rgb):
    if not rgb or not isinstance(rgb, (tuple, list)) or len(rgb) < 3:
        return 'Unknown'
    return f"RGB({int(rgb[0])},{int(rgb[1])},{int(rgb[2])})"


def rgb_to_color_name(rgb_string):
    """Convert RGB string to human-readable color name."""
    if not rgb_string or rgb_string in ['Unknown', 'N/A']:
        return 'Unknown'
    
    # Extract RGB values from string like "RGB(255,205,65)"
    match = re.search(r'RGB\((\d+),(\d+),(\d+)\)', rgb_string)
    if not match:
        return 'Unknown'
    
    try:
        r, g, b = int(match.group(1)), int(match.group(2)), int(match.group(3))
        rgb_tuple = (r, g, b)

        # ✅ Special case: RGB(211,211,211) → Yellow
        if rgb_tuple == (211, 211, 211):
            return 'Yellow'
        
        # Check if it matches our target colors first
        if color_distance(rgb_tuple, GREEN_TARGET) <= COLOR_TOLERANCE:
            return 'Green'
        elif color_distance(rgb_tuple, YELLOW_TARGET) <= COLOR_TOLERANCE:
            return 'Yellow'
        
        # Additional yellow detection logic
        if r > 200 and g > 150 and b < 120 and (r + g) > 2.5 * b:
            return 'Yellow'
        
        # Other heuristics
        if r > 200 and g > 200 and b > 200:
            return 'Gray'  # ✅ Change White/Light Gray → Gray
        elif r < 100 and g < 100 and b < 100:
            return 'Gray'  # ✅ Change Black/Dark Gray → Gray
        elif r > g and r > b and r > 150:
            return 'Red'
        elif g > r and g > b and g > 150:
            return 'Green'
        elif b > r and b > g and b > 150:
            return 'Gray'  # ✅ Change Blue → Gray
        elif r > 150 and g > 150 and b < 100:
            return 'Yellow'
        elif abs(r - g) < 30 and abs(g - b) < 30 and abs(r - b) < 30:
            return 'Gray' if r > 150 else 'Gray'  # Normalize all light gray shades to 'Gray'
        else:
            return 'Other'
    except Exception:
        return 'Unknown'


def clean_section_name(section_str):
    """Remove 'Threshold 2024 Threshold 2025' from section name."""
    if not section_str or not isinstance(section_str, str):
        return section_str
    
    # Remove the specific text pattern
    cleaned = section_str.replace("Threshold 2024 Threshold 2025", "").strip()
    
    # Clean up any double spaces that might result
    cleaned = re.sub(r'\s+', ' ', cleaned).strip()
    
    return cleaned











# ---------------- Text/shape based color extraction (PyMuPDF) ----------------

def extract_colors_advanced_text_analysis(pdf_path):
    """
    Use PyMuPDF to extract text color and background shape fill colors that overlap numeric text.
    Returns dict mapping unique key -> color info dict.
    """
    colors_info = {}
    if not PYMUPDF_AVAILABLE:
        print("PyMuPDF not available: skipping advanced text/shape color extraction.")
        return colors_info

    try:
        doc = fitz.open(pdf_path)
        for page_num in range(len(doc)):
            page = doc[page_num]
            text_dict = page.get_text("dict")

            # collect spans with bbox
            text_positions = {}
            for block in text_dict.get("blocks", []):
                if "lines" not in block:
                    continue
                for line in block["lines"]:
                    for span in line["spans"]:
                        text = span.get("text", "").strip()
                        if not text or not re.search(r'\d+\.?\d*', text):
                            continue
                        bbox = span.get("bbox", None)
                        color_val = span.get("color", None)  # could be int or tuple
                        
                        # Create unique key with page, position, and text
                        if bbox:
                            x0, y0 = bbox[0], bbox[1]
                            position_key = f"p{page_num}_{int(x0)}_{int(y0)}_{text}"
                        else:
                            position_key = f"p{page_num}_nopos_{text}"
                        
                        # Try parse color_val into RGB
                        rgb = None
                        try:
                            if isinstance(color_val, int):
                                r = (color_val >> 16) & 255
                                g = (color_val >> 8) & 255
                                b = color_val & 255
                                rgb = (r, g, b)
                            elif isinstance(color_val, (list, tuple)) and len(color_val) >= 3:
                                rgb = tuple(int(255 * float(x)) for x in color_val[:3])
                        except:
                            rgb = None

                        if rgb:
                            rgb_norm = normalize_color_tuple(rgb)
                            colors_info[position_key] = {
                                "method": "text_color",
                                "dominant_color": rgb_norm,
                                "rgb_string": rgb_to_string(rgb_norm),
                                "confidence": 1.0,
                                "page": page_num,
                                "text": text,
                                "bbox": bbox
                            }
                        if bbox:
                            text_positions[position_key] = bbox

            # Extract drawings/shapes and try match rectangles to text bbox
            try:
                drawings = page.get_drawings()
                for drawing in drawings:
                    # drawing.get('fill') may be tuple in 0..1 floats or None
                    fill = drawing.get("fill", None)
                    if not fill:
                        continue
                    # convert fill to 0..255 ints if necessary
                    try:
                        if isinstance(fill, (list, tuple)) and len(fill) >= 3:
                            r = int(max(0, min(255, round(fill[0] * 255))))
                            g = int(max(0, min(255, round(fill[1] * 255))))
                            b = int(max(0, min(255, round(fill[2] * 255))))
                            fill_rgb = (r, g, b)
                        elif isinstance(fill, int):
                            r = (fill >> 16) & 255
                            g = (fill >> 8) & 255
                            b = fill & 255
                            fill_rgb = (r, g, b)
                        else:
                            continue
                    except Exception:
                        continue

                    # check items for rectangles ('re')
                    for item in drawing.get("items", []):
                        if not item:
                            continue
                        if item[0] == "re":
                            rect_coords = item[1]
                            try:
                                rect = fitz.Rect(rect_coords)
                            except Exception:
                                continue
                            # compare with text positions
                            for position_key, bbox in list(text_positions.items()):
                                text_rect = fitz.Rect(bbox)
                                if rect.intersects(text_rect):
                                    normalized = normalize_color_tuple(fill_rgb)
                                    # Update existing entry or create new one
                                    if position_key in colors_info:
                                        colors_info[position_key].update({
                                            "method": "background_shape",
                                            "dominant_color": normalized,
                                            "rgb_string": rgb_to_string(normalized),
                                            "confidence": 0.9
                                        })
                                    else:
                                        # Extract text from position_key for new entries
                                        text_part = position_key.split('_')[-1]
                                        colors_info[position_key] = {
                                            "method": "background_shape",
                                            "dominant_color": normalized,
                                            "rgb_string": rgb_to_string(normalized),
                                            "confidence": 0.9,
                                            "page": page_num,
                                            "text": text_part,
                                            "bbox": bbox
                                        }
            except Exception:
                # drawing extraction may fail on complex PDFs; ignore and continue
                pass

        doc.close()
    except Exception as e:
        print(f"extract_colors_advanced_text_analysis error: {e}")
    return colors_info


# ---------------- Data cleaning + threshold helpers ----------------

def clean_value(value):
    """Return float if parseable, else None. Treat NA variations as None."""
    if value is None:
        return None
    if isinstance(value, (int, float)):
        return float(value)
    s = str(value).strip()
    if s == "":
        return None
    if s.lower() in {"n/a", "na", "n/a*", "–––", "—", "-"}:
        return None
    # Remove commas
    s_norm = s.replace(",", "")
    # Remove trailing % if present (we will interpret percentages as numeric value)
    is_percent = s_norm.endswith("%")
    if is_percent:
        s_norm = s_norm[:-1].strip()
    # Handle formats like 12/1,000 or '/1,000'
    match = re.search(r'(\d+\.?\d*)\s*(?:/|per)\s*1,?000', s_norm)
    if match:
        try:
            return float(match.group(1))
        except:
            return None
    # Generic number
    match = re.search(r'(\d+(\.\d+)?)', s_norm)
    if match:
        try:
            val = float(match.group(1))
            # If original had %, keep the numeric form (e.g., 95.5 -> 95.5)
            return val
        except:
            return None
    return None


def parse_threshold(threshold_str):
    """
    Return only the operator and numerical value, removing % and other symbols.
    Example: '≥ 50.00%' -> '≥ 50.00'
    If cannot parse or is empty, returns None
    """
    if not threshold_str:
        return None
    s = str(threshold_str).strip()
    if s.lower() in {"n/a", "na", "", "—", "–––"}:
        return None
    
    # Extract operator and number, removing % and other symbols
    if re.search(r'[≥≤>=<=]', s) and re.search(r'\d+(\.\d+)?', s):
        # Normalize operators
        s = s.replace(">=", "≥").replace("<=", "≤")
        
        # Extract operator
        op = None
        if "≥" in s:
            op = "≥"
        elif "≤" in s:
            op = "≤"
        
        # Extract number (remove % and other non-numeric characters)
        number_match = re.search(r'(\d+(\.\d+)?)', s)
        if op and number_match:
            value = number_match.group(1)
            return f"{op} {value}"
    
    return None


def extract_threshold_parts(threshold_str):
    """
    Extract operator and value from threshold string for comparison purposes.
    Example: '≥ 50.00%' -> ('≥', 50.00)
    """
    if not threshold_str:
        return None, None
    s = str(threshold_str).strip()
    if s.lower() in {"n/a", "na", "", "—", "–––"}:
        return None, None

    # Normalize common ascii variants
    s = s.replace(">=", "≥").replace("<=", "≤")
    # find operator
    op = None
    if "≥" in s:
        op = "≥"
    elif "≤" in s:
        op = "≤"
    elif ">=" in s:
        op = "≥"
    elif "<=" in s:
        op = "≤"

    # Extract number
    number_match = re.search(r'(\d+(\.\d+)?)', s)
    if not number_match:
        return op, None
    try:
        val = float(number_match.group(1))
        return op, val
    except:
        return op, None


def check_performance(performance, operator, threshold):
    """Return True/False if comparison holds, or None if cannot decide."""
    if performance is None or operator is None or threshold is None:
        return None
    try:
        perf = float(performance)
        thr = float(threshold)
        if operator == '≤':
            return perf <= thr
        if operator == '≥':
            return perf >= thr
        # fallback: if unknown operator, return None
        return None
    except Exception:
        return None


def format_number(value):
    """Format numbers as string with 2 decimal places, return 'N/A' for None."""
    if value is None:
        return 'N/A'
    try:
        # preserve integer display if it's an integer (optional)
        v = float(value)
        return f"{v:.2f}"
    except:
        return str(value)


# ---------------- Table analysis ----------------

def determine_cell_color(text_value, colors_info, current_page=None, text_bbox=None, current_section=""):
    """Given a text cell (performance string), find the best matching color from colors_info using page, position, and section context."""
    if text_value is None:
        return 'N/A'
    text_str = str(text_value).strip()
    if text_str == "" or text_str.lower() in {"n/a", "na", "n/a*"}:
        return 'N/A'

    # Enhanced matching for SUPPLEMENTAL eCQM and INFORMATIONAL MEASURES sections
    current_section_upper = current_section.upper() if current_section else ""
    is_supplemental_or_informational = "SUPPLEMENTAL" in current_section_upper or "INFORMATIONAL" in current_section_upper

    # PRIORITY FIX: Check for cell background colors first (from image analysis)
    if current_page is not None:
        # Look for cell background matches first
        cell_bg_key = f"page_{current_page}_cell_bg_{text_str}"
        for key, info in colors_info.items():
            if cell_bg_key in key and info.get("type") == "cell_background":
                bg_color = info.get("background_color")
                if bg_color and len(bg_color) >= 3:
                    print(f"        🎯 Page {current_page}: Found cell background for '{text_str}' -> RGB{bg_color}")
                    return rgb_to_string(bg_color)
        
        # Also check for exact text matches in cell backgrounds
        for key, info in colors_info.items():
            if f"page_{current_page}" in key and info.get("type") == "cell_background":
                stored_text = info.get("text", "")
                if stored_text == text_str:
                    bg_color = info.get("background_color")
                    if bg_color and len(bg_color) >= 3:
                        print(f"        📍 Page {current_page}: Text match cell background for '{text_str}' -> RGB{bg_color}")
                        return rgb_to_string(bg_color)

    # If we have page information, prioritize matches from the same page
    if current_page is not None:
        page_matches = []
        other_page_matches = []
        
        for key, info in colors_info.items():
            if key.startswith(f"p{current_page}_"):
                # Same page match
                stored_text = info.get("text", "")
                if text_str == stored_text or text_str in key:
                    page_matches.append((key, info))
                # For supplemental/informational sections, also try partial matches
                elif is_supplemental_or_informational and stored_text and (text_str in stored_text or stored_text in text_str):
                    page_matches.append((key, info))
            else:
                # Different page match
                stored_text = info.get("text", "")
                if text_str == stored_text or text_str in key:
                    other_page_matches.append((key, info))
                # For supplemental/informational sections, also try partial matches
                elif is_supplemental_or_informational and stored_text and (text_str in stored_text or stored_text in text_str):
                    other_page_matches.append((key, info))
        
        # Prioritize exact page matches first
        if page_matches:
            # If we have bbox information, try to find closest position match
            if text_bbox is not None:
                x0, y0 = int(text_bbox[0]), int(text_bbox[1])
                best_match = None
                min_distance = float('inf')
                
                for key, info in page_matches:
                    try:
                        key_parts = key.split('_')
                        if len(key_parts) >= 4:
                            key_x, key_y = int(key_parts[1]), int(key_parts[2])
                            distance = abs(key_x - x0) + abs(key_y - y0)
                            if distance < min_distance:
                                min_distance = distance
                                best_match = (key, info)
                    except:
                        continue
                
                if best_match:
                    _, info = best_match
                    dom = info.get("dominant_color")
                    dom_norm = normalize_color_tuple(dom)
                    if dom_norm:
                        return rgb_to_string(dom_norm)
                    return info.get("rgb_string", "Unknown")
            
            # If no bbox or no close position match, use first page match
            key, info = page_matches[0]
            dom = info.get("dominant_color")
            dom_norm = normalize_color_tuple(dom)
            if dom_norm:
                return rgb_to_string(dom_norm)
            return info.get("rgb_string", "Unknown")
        
        # If no page matches but we have other page matches, use them as fallback
        elif other_page_matches:
            key, info = other_page_matches[0]
            dom = info.get("dominant_color")
            dom_norm = normalize_color_tuple(dom)
            if dom_norm:
                return rgb_to_string(dom_norm)
            return info.get("rgb_string", "Unknown")

    # Enhanced fallback matching for supplemental/informational sections
    if is_supplemental_or_informational:
        # Try more flexible matching for these sections
        for key, info in colors_info.items():
            stored_text = info.get("text", "")
            if stored_text:
                # Try exact match first
                if text_str == stored_text:
                    dom = info.get("dominant_color")
                    dom_norm = normalize_color_tuple(dom)
                    if dom_norm:
                        return rgb_to_string(dom_norm)
                    return info.get("rgb_string", "Unknown")
                # Try substring matches
                elif text_str in stored_text or stored_text in text_str:
                    dom = info.get("dominant_color")
                    dom_norm = normalize_color_tuple(dom)
                    if dom_norm:
                        return rgb_to_string(dom_norm)
                    return info.get("rgb_string", "Unknown")

    # Fallback: Direct text match (old behavior)
    for key, info in colors_info.items():
        if text_str in key or key.endswith(f"_{text_str}"):
            dom = info.get("dominant_color")
            dom_norm = normalize_color_tuple(dom)
            if dom_norm:
                return rgb_to_string(dom_norm)
            return info.get("rgb_string", "Unknown")

    # Final fallback: Partial match
    for key, info in colors_info.items():
        stored_text = info.get("text", "")
        if stored_text and (text_str in stored_text or stored_text in text_str):
            dom = info.get("dominant_color")
            dom_norm = normalize_color_tuple(dom)
            if dom_norm:
                return rgb_to_string(dom_norm)
            return info.get("rgb_string", "Unknown")

    return 'Unknown'



def clean_measure_name(measure_str):
    """Clean measure name text and remove unwanted symbols (?, %, &, /, \) after sentence ends."""
    if not measure_str or not isinstance(measure_str, str):
        return measure_str
    s = measure_str.strip()

    # Remove numeric parts, thresholds, trailing parentheses
    s = re.sub(r'\s*[≥≤]\s*\d+\.?\d*%?', '', s)
    s = re.sub(r'\s*\(\s*[\d\.,%/\\]+\s*\)\s*', '', s)
    s = re.sub(r'\s*\d+\.?\d*%?', '', s)
    s = re.sub(r'\s{2,}', ' ', s)

    # Remove unwanted symbols (?, %, &, /, \) **after the main text**
    # Keep letters, numbers, spaces, comma, period, hyphen
    s = re.sub(r'[?%&/\\]+', '', s)

    return s.strip()



def analyze_table(df, current_section="", colors_info=None, global_measure_tracker=None, table_page=None):
    # DEBUG: Special focus on page 5 to see why ADULT HEALTH and BEHAVIORAL HEALTH are missing
    if table_page == 5:
        print(f"\n🔍 DEBUG PAGE 5 - Table shape: {df.shape}")
        print(f"📋 Starting section: '{current_section}'")
        print(f"📋 Table content preview:")
        for i, (_, row) in enumerate(df.iterrows()):
            row_text = ' '.join([str(cell) for cell in row if str(cell).strip() and str(cell) != 'nan'])
            if row_text.strip():
                print(f"  Row {i+1}: {row_text[:120]}...")
            if i >= 30:  # Show more rows to see ADULT HEALTH and BEHAVIORAL HEALTH
                print(f"  ... (showing first 30 rows of {len(df)} total)")
                break
    """
    df : pandas.DataFrame (from camelot.table.df)
    colors_info : dict from extraction functions mapping unique keys -> color info
    global_measure_tracker : dict to track measure names across tables
    table_page : int, page number of the current table
    Returns: (list of result dicts, updated current_section, updated global_measure_tracker)
    """
    results = []
    if colors_info is None:
        colors_info = {}
    if global_measure_tracker is None:
        global_measure_tracker = {'current_measure': ''}

    # iterate rows
    for idx in range(len(df)):
        row = df.iloc[idx].astype(str).fillna('').values.tolist()
        row_str = " ".join(row).strip()

        # skip empty rows or rows with mostly empty cells
        if not row_str or len([cell for cell in row if cell.strip() != '']) < 2:
            continue

        # Detect section header heuristics - preserve as current_section
        up = row_str.upper()
        
        # More flexible section detection - check each section individually
        section_detected = False
        if "WOMEN'S HEALTH" in up:
            current_section = "WOMEN'S HEALTH"
            section_detected = True
        elif "ADULT HEALTH" in up:
            current_section = "ADULT HEALTH"
            section_detected = True
        elif "BEHAVIORAL HEALTH" in up:
            current_section = "BEHAVIORAL HEALTH"
            section_detected = True
        elif "PEDIATRIC HEALTH" in up:
            current_section = "PEDIATRIC HEALTH"
            section_detected = True
        elif "EFFICIENCY" in up and "YOUR" in up and "PERFORMANCE" in up:
            current_section = "EFFICIENCY_SKIP"
            section_detected = True
        elif "SUPPLEMENTAL" in up:
            current_section = row_str
            section_detected = True
        elif "EFFICIENCY" in up:
            current_section = row_str
            section_detected = True
        
        if section_detected:
            if table_page == 5:  # DEBUG for page 5
                print(f"🔍 DEBUG: Found section '{current_section}' in row {idx+1}: {row_str[:80]}...")
            # Also debug section detection for Adult Health and Behavioral Health specifically
            if "ADULT HEALTH" in current_section or "BEHAVIORAL HEALTH" in current_section:
                print(f"🎯 FOUND SECTION: '{current_section}' on page {table_page}, row {idx+1}: {row_str[:80]}...")
            continue

        # Skip all rows in the specific EFFICIENCY section to be filtered
        if current_section == "EFFICIENCY_SKIP":
            continue

        # Improved measure name detection
        has_measure_keywords = any(word in row_str for word in ["HEDIS", "Rate", "Assessment", "Screening", "Test", "Measure"])
        has_no_thresholds = not any(op in row_str for op in ["≥", "≤", ">=", "<="])
        has_descriptive_text = len([word for word in row_str.split() if word.isalpha() and len(word) > 2]) >= 2
        
        # Check if this row looks like a measure name
        if (has_measure_keywords or has_descriptive_text) and has_no_thresholds:
            measure_candidate = clean_measure_name(row_str)
            if measure_candidate and len(measure_candidate) > 10:  # Require meaningful length
                global_measure_tracker['current_measure'] = measure_candidate
                continue

        # Find threshold cells (containing ≥ or ≤ or >= <=) and a numeric performance cell
        threshold_cells = [c for c in row if re.search(r'[≥≤>=<=]', c)]
        numeric_cells = [c for c in row if re.search(r'\d+(\.\d+)?', c) and not re.search(r'[≥≤>=<=]', c)]

        # DEBUG: Show what section we're processing data for on page 5
        if table_page == 5 and len(threshold_cells) >= 1 and len(numeric_cells) >= 1:
            print(f"        🔍 DEBUG: Section '{current_section}' processing row {idx+1} with {len(threshold_cells)} thresholds, {len(numeric_cells)} numeric values")
            print(f"            Row content: {row_str[:100]}...")

        # Only process rows that have performance data (at least 2 thresholds + 1 numeric)
        if len(threshold_cells) >= 2 and len(numeric_cells) >= 1:
            # Keep thresholds as complete strings
            thresh_2024 = parse_threshold(threshold_cells[0])
            thresh_2025 = parse_threshold(threshold_cells[1])
            
            # Select the most likely performance value (prefer rightmost numeric cell)
            perf_val_raw = numeric_cells[-1] if numeric_cells else None
            
            # Skip if performance value looks like a year or other non-performance number
            if perf_val_raw and re.match(r'^20\d{2}$', perf_val_raw.strip()):
                continue

            perf_clean = clean_value(perf_val_raw)
            
            # Extract operator and value for comparison (but keep full string for display)
            op2024, val2024 = extract_threshold_parts(thresh_2024)
            op2025, val2025 = extract_threshold_parts(thresh_2025)

            # Only proceed if we have valid performance and threshold data
            if perf_clean is None or op2025 is None or val2025 is None:
                continue

            meets2025 = check_performance(perf_clean, op2025, val2025)

            # Try to get approximate bbox for the performance cell (rough estimation based on table position)
            # This is an approximation since camelot doesn't give exact text positions
            estimated_bbox = None
            if table_page is not None:
                # Rough estimation - you might need to adjust these values based on your PDF layout
                row_height = 20  # estimated row height in points
                col_width = 100  # estimated column width in points
                perf_col_index = len(row) - 1  # assuming performance is in last column
                estimated_x = perf_col_index * col_width
                estimated_y = idx * row_height
                estimated_bbox = (estimated_x, estimated_y, estimated_x + col_width, estimated_y + row_height)

            # Determine extracted color for the perf cell string with page context
            extracted_color = determine_cell_color(perf_val_raw, colors_info, table_page, estimated_bbox, current_section)
            
            # Determine expected color
            expected_rgb_tuple = GREEN_TARGET if meets2025 else YELLOW_TARGET
            expected_color_str = f"{rgb_to_string(expected_rgb_tuple)} - {'Green' if meets2025 else 'Yellow'}"

            # Colors match check: exact match on RGB strings (if extracted_color is RGB)
            colors_match = False
            if isinstance(extracted_color, str) and extracted_color.startswith("RGB"):
                expected_rgb_only = rgb_to_string(expected_rgb_tuple)
                colors_match = extracted_color == expected_rgb_only

            # Use global measure tracker for consistent measure names
            measure_name = global_measure_tracker.get('current_measure', 'Unknown Measure')

            # Get actual color name based on RGB
            actual_color_name = rgb_to_color_name(extracted_color)

            result = {
                "Section": clean_section_name(current_section),  # Apply section cleaning filter
                "Measure Name": measure_name,
                "Performance Value": format_number(perf_clean),
                "PDF Cell Color": extracted_color,
                "Actual Color": actual_color_name,
                "Page": table_page if table_page is not None else 'Unknown',
                "Threshold 2024": thresh_2024 if thresh_2024 else 'N/A',
                "Threshold 2025": thresh_2025 if thresh_2025 else 'N/A',
                "Meets 2025": "N/A" if meets2025 is None else (str(meets2025)),
                "Expected Color": expected_color_str,
                "Colors Match": colors_match,
                # "Color Analysis": f"PDF: {extracted_color}, Expected: {expected_color_str}"
            }
            results.append(result)

    return results, current_section, global_measure_tracker


# ---------------- Image-based color extraction (placeholder function) ----------------

def extract_colors_from_pdf_image(pdf_path, page_num=0, dpi=200):
    """
    Placeholder function for image-based color extraction.
    This should be implemented based on your specific image processing needs.
    """
    return {}


# ---------------- Main analyzer ----------------

def analyze_pdf(pdf_path):
    """Top-level orchestration: extract colors, extract tables, analyze and export CSV."""
    print(f"Starting analysis for: {pdf_path}")
    if not os.path.exists(pdf_path):
        print("PDF file not found:", pdf_path)
        return

    print("Phase 1: extracting text & shape based colors (if available)...")
    text_colors = extract_colors_advanced_text_analysis(pdf_path)
    print(f"Text/shape colors found: {len(text_colors)}")

    all_colors = text_colors.copy()

    if PYMUPDF_AVAILABLE:
        try:
            doc = fitz.open(pdf_path)
            total_pages = len(doc)
            doc.close()
        except Exception:
            total_pages = 0

        print("Phase 2: image-based color extraction (pages -> pixels)...")
        for p in range(total_pages):
            print(f"  Page {p+1}/{total_pages} ...", end="")
            try:
                page_colors = extract_colors_from_pdf_image(pdf_path, page_num=p, dpi=200)
                # Merge giving priority to higher confidence items (image > text_color)
                for k, v in page_colors.items():
                    if k not in all_colors or v.get("confidence", 0) > all_colors.get(k, {}).get("confidence", 0):
                        all_colors[k] = v
                print(f" found {len(page_colors)}")
            except Exception as e:
                print(" error:", e)
        print(f"Total distinct numeric elements with color info: {len(all_colors)}")
    else:
        print("PyMuPDF not available; skipping page image analysis.")

    # Phase 3: Extract tables using camelot (if available)
    if not CAMELot_AVAILABLE:
        print("Camelot not available. Install camelot-py[cv] to extract tables (pip).")
        print("If you have already installed it, ensure ghostscript/poppler are on PATH.")
        return

    print("Phase 3: extracting tables with Camelot (lattice + stream)...")
    try:
        tables_lattice = camelot.read_pdf(pdf_path, pages='all', flavor='lattice')
        tables_stream = camelot.read_pdf(pdf_path, pages='all', flavor='stream')
        print(f"Found {len(tables_lattice)} lattice tables and {len(tables_stream)} stream tables.")
    except Exception as e:
        print("Camelot table extraction failed:", e)
        return

    print("Phase 4: analyzing tables and matching colors...")
    all_results = []
    current_section = ""
    global_measure_tracker = {'current_measure': ''}
    
    # Process ALL lattice tables (not just first one per page)
    for i, t in enumerate(tables_lattice):
        try:
            print(f"  Processing lattice table {i+1}/{len(tables_lattice)} (page {t.page})...")
            res, current_section, global_measure_tracker = analyze_table(
                t.df, 
                current_section=current_section, 
                colors_info=all_colors,
                global_measure_tracker=global_measure_tracker,
                table_page=t.page
            )
            if res:
                all_results.extend(res)
        except Exception as e:
            print(f"Error analyzing lattice table {i+1}: {e}")

    # If too few results, also try stream tables
    if len(all_results) < 5:
        print("Low results from lattice tables, trying stream tables...")
        for i, t in enumerate(tables_stream):
            try:
                print(f"  Processing stream table {i+1}/{len(tables_stream)} (page {t.page})...")
                res, current_section, global_measure_tracker = analyze_table(
                    t.df, 
                    current_section=current_section, 
                    colors_info=all_colors,
                    global_measure_tracker=global_measure_tracker,
                    table_page=t.page
                )
                if res:
                    # dedupe by measure + perf (but allow different sections)
                    for r in res:
                        is_duplicate = any((
                            existing['Measure Name'] == r['Measure Name'] and 
                            existing['Performance Value'] == r['Performance Value'] and
                            existing['Section'] == r['Section']
                        ) for existing in all_results)
                        if not is_duplicate:
                            all_results.append(r)
            except Exception as e:
                print(f"Error analyzing stream table {i+1}: {e}")

    # Save results
    if all_results:
        df_out = pd.DataFrame(all_results)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_file = f"performance_analysis_with_colors_{timestamp}.csv"
        df_out.to_csv(output_file, index=False)
        print(f"Analysis complete. Results saved to: {output_file}")
        print(f"Total performance metrics extracted: {len(all_results)}")
        
        # summary 
        try:
            counts = df_out['PDF Cell Color'].value_counts()
            print("\nDetected colors summary (top):")
            for color, cnt in counts.head(10).items():
                print(f"  {color}: {cnt}")
                
            # Also show actual color names summary
            actual_counts = df_out['Actual Color'].value_counts()
            print("\nActual color names summary:")
            for color, cnt in actual_counts.items():
                print(f"  {color}: {cnt}")
        except Exception:
            pass
    else:
        print("No performance metric rows were found in extracted tables.")


# ---------------- CLI entry ----------------

if __name__ == "__main__":
    if len(sys.argv) > 1:
        pdf_file = sys.argv[1]
    else:
        pdf_file = "report.pdf"
    analyze_pdf(pdf_file)















