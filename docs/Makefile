# Sphinx 文档构建 Makefile

.PHONY: help html latexpdf clean

help:
	@echo "可用命令:"
	@echo "  make html       - 构建 HTML 文档"
	@echo "  make latexpdf   - 构建 LaTeX PDF 文档"
	@echo "  make clean      - 清理构建文件"

html:
	cd api_reference && sphinx-build -b html . _build/html

latexpdf:
	cd api_reference && sphinx-build -b latex . _build/latex
	cd api_reference/_build/latex && make

clean:
	rm -rf api_reference/_build

