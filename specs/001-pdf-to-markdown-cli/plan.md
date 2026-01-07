# Implementation Plan: PDF to Markdown CLI

**Branch**: `001-pdf-to-markdown-cli` | **Date**: 2026-01-07 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/001-pdf-to-markdown-cli/spec.md`

## Summary

PDFファイルまたは画像ファイル（PNG等）を読み込み、Google Gemini APIを使用してMarkdown形式に変換するCLIツール。ページ単位の逐次処理により大きなファイルにも対応し、失敗時は3回リトライ後にスキップして部分出力を許容する。

## Technical Context

**Language/Version**: Python 3.11+
**Primary Dependencies**: google-genai (Gemini API), pypdfium2 (PDF処理), Pillow (画像処理), click (CLI)
**Storage**: ファイルシステム（入力PDF/PNG、出力Markdown）
**Testing**: pytest
**Target Platform**: macOS/Linux/Windows CLI
**Project Type**: single
**Performance Goals**: 10ページ60秒以内（SC-001準拠）
**Constraints**: インターネット接続必須、Gemini API キー必要
**Scale/Scope**: 単一ユーザー、ローカル実行

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

Constitution is in template state (not yet customized for this project). Proceeding with standard best practices:

- [x] **Test-First**: TDDでテスト先行開発
- [x] **CLI Interface**: stdin/args → stdout/fileでテキストI/O
- [x] **Simplicity**: 最小限の機能で開始、YAGNIを適用
- [x] **Error Handling**: 明確なエラーメッセージ

## Project Structure

### Documentation (this feature)

```text
specs/001-pdf-to-markdown-cli/
├── spec.md              # Feature specification
├── plan.md              # This file
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output
├── quickstart.md        # Phase 1 output
├── contracts/           # Phase 1 output (CLI interface spec)
└── tasks.md             # Phase 2 output (/speckit.tasks command)
```

### Source Code (repository root)

```text
src/
├── pdf_to_markdown/
│   ├── __init__.py
│   ├── cli.py           # CLIエントリーポイント (click)
│   ├── converter.py     # 変換ロジック
│   ├── gemini_client.py # Gemini API クライアント
│   ├── pdf_handler.py   # PDF読み込み・ページ分割
│   ├── image_handler.py # 画像ファイル処理
│   └── output.py        # Markdown出力処理
└── __init__.py

tests/
├── unit/
│   ├── test_converter.py
│   ├── test_pdf_handler.py
│   ├── test_image_handler.py
│   └── test_output.py
├── integration/
│   ├── test_cli.py
│   └── test_gemini_client.py
└── conftest.py
```

**Structure Decision**: Single project structure selected. CLIツールとして単一のPythonパッケージで実装。

## Complexity Tracking

> No constitution violations - standard CLI tool structure.

No complexity justifications needed.
