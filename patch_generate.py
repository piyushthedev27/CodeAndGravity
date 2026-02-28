import re

with open("index.html", "r", encoding="utf-8") as f:
    idx = f.read()

# Replace V1_SIMS, V2_SIMS, V3_SIMS arrays with python formatting placeholders
idx = re.sub(r'const V1_SIMS = \[.*?\];', 'const V1_SIMS = {v1_js};', idx, flags=re.DOTALL)
idx = re.sub(r'const V2_SIMS = \[.*?\];', 'const V2_SIMS = {v2_js};', idx, flags=re.DOTALL)
idx = re.sub(r'const V3_SIMS = \[.*?\];', 'const V3_SIMS = {v3_js};', idx, flags=re.DOTALL)

# Add V4 section
v4_section = """
        <!-- VERSION 4 SECTION -->
        <section class="v4">
            <div class="section-header">
                <h2>Version 4.0</h2>
                <div class="line"></div>
                <span class="card-num" style="color: #ec4899">BOLD_COMIC_POP</span>
            </div>
            <div class="grid" id="v4-grid">
                <!-- V4 CARDS INJECTED HERE -->
            </div>
        </section>"""
idx = idx.replace('<!-- VERSION 3 SECTION -->', v4_section + '\n\n        <!-- VERSION 3 SECTION -->')

# Add V4 JS
idx = idx.replace('const V3_SIMS = {v3_js};', 'const V3_SIMS = {v3_js};\n        const V4_SIMS = {v4_js};')
idx = idx.replace("const v3Grid = document.getElementById('v3-grid');", "const v4Grid = document.getElementById('v4-grid');\n        const v3Grid = document.getElementById('v3-grid');")
idx = idx.replace("V3_SIMS.forEach(s => v3Grid.appendChild(createCard(s, 'v3')));", "V4_SIMS.forEach(s => v4Grid.appendChild(createCard(s, 'v4')));\n        V3_SIMS.forEach(s => v3Grid.appendChild(createCard(s, 'v3')));")

# Update count-total to {total_count}
idx = re.sub(r'<div class="stat-val" id="count-total">\d+</div>', '<div class="stat-val" id="count-total">{total_count}</div>', idx)
# Update version from 1.2 to 1.3
idx = idx.replace("Physics Automation v1.2", "Physics Automation v1.3")

# Python double curly braces for CSS
idx = idx.replace("{", "{{").replace("}", "}}")
idx = idx.replace("{{v1_js}}", "{v1_js}").replace("{{v2_js}}", "{v2_js}").replace("{{v3_js}}", "{v3_js}").replace("{{v4_js}}", "{v4_js}")
idx = idx.replace("{{total_count}}", "{total_count}")

with open("generate_all.py", "r", encoding="utf-8") as f:
    gen = f.read()

gen = gen.replace("import os", "import os\n\nINDEX_TEMPLATE = \"\"\"" + idx + "\"\"\"")

# Add the index builder logic inside generate()
builder = """
    v1_js_list = []
    v2_js_list = []
    v3_js_list = []
    v4_js_list = []
    total_count = 0
"""
gen = gen.replace('    VERSION_OFFSET = {"v1": 0, "v2": 15, "v3": 30, "v4": 45}', '    VERSION_OFFSET = {"v1": 0, "v2": 15, "v3": 30, "v4": 45}\n' + builder)

tracker = """
            sim_dict = {"num": global_num_str, "title": sim["title"], "file": filepath.replace("\\\\", "/")}
            if version == "v1": v1_js_list.append(sim_dict)
            elif version == "v2": v2_js_list.append(sim_dict)
            elif version == "v3": v3_js_list.append(sim_dict)
            elif version == "v4": v4_js_list.append(sim_dict)
            total_count += 1
"""
gen = gen.replace('            print(f"Generating {filepath}...")', '            print(f"Generating {filepath}...")\n' + tracker)

writer = """
    index_html = INDEX_TEMPLATE.format(
        v1_js=json.dumps(v1_js_list),
        v2_js=json.dumps(v2_js_list),
        v3_js=json.dumps(v3_js_list),
        v4_js=json.dumps(v4_js_list),
        total_count=total_count
    )
    with open("index.html", "w", encoding="utf-8") as f:
        f.write(index_html)
    print("Generated index.html")
"""

gen = gen.replace('if __name__ == "__main__":', writer + '\nif __name__ == "__main__":')

with open("generate_all.py", "w", encoding="utf-8") as f:
    f.write(gen)
