raw_depth = "  23.5 см  "
clean_str = raw_depth.replace("см", "").strip()
depth = float(clean_str)
total_depth = depth + 2.5
print(f"Чистая глубина: {raw_depth}, с запасом {total_depth}")