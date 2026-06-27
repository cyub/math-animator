.PHONY: ols gd install clean preview help

VENV     := .venv/bin/python
QUALITY  := h
FORMAT   := mp4
OUTPUT   := media/videos

help:
	@echo "用法:"
	@echo "  make ols          渲染最小二乘法 demo (1080p mp4)"
	@echo "  make gd           渲染梯度下降 demo"
	@echo "  make preview      渲染 ols 并自动播放"
	@echo "  make install      安装依赖到 .venv"
	@echo "  make clean        清理 media/ 缓存"
	@echo ""
	@echo "可覆盖变量:"
	@echo "  make ols QUALITY=m FORMAT=gif   # 720p gif"

install:
	uv sync || $(VENV) -m pip install -r requirements.txt

ols:
	$(VENV) -m manim render scenes/ols/scene.py OLSAnimation \
		-q$(QUALITY) --format=$(FORMAT)

gd:
	$(VENV) -m manim render scenes/gradient_descent/scene.py GDAnimation \
		-q$(QUALITY) --format=$(FORMAT)

preview: ols
	$(VENV) -m manim render scenes/ols/scene.py OLSAnimation \
		-q$(QUALITY) --format=$(FORMAT) -p

clean:
	rm -rf media/videos media/images media/Tex media/partial_movie_files
