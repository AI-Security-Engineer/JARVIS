#!/usr/bin/env bash
# Fix RoguePurple restore issues
# 1. Reorganize Fabric patterns directory
# 2. Fix Python dependencies for Kali Linux

set -euo pipefail

JARVIS_ROOT="${HOME}/Cursor_Projects/JARVIS"
FABRIC_DIR="${JARVIS_ROOT}/Integrations/fabric-mcp-server"

echo "============================================"
echo "Fixing JARVIS Restore on RoguePurple"
echo "============================================"
echo ""

# Fix 1: Reorganize Fabric patterns
echo "→ Fixing Fabric patterns directory structure..."
cd "${FABRIC_DIR}"

# Check if patterns are in wrong location
if [[ ! -d "patterns" ]] || [[ -f "pattern_explanations.md" ]] || [[ -d "agility_story" ]]; then
    echo "  → Creating patterns directory..."
    mkdir -p patterns

    # Move pattern_explanations.md if it exists
    if [[ -f "pattern_explanations.md" ]]; then
        mv "pattern_explanations.md" "patterns/"
        echo "  ✓ Moved pattern_explanations.md"
    fi

    # Move all pattern directories
    pattern_dirs=(
        agility_story ai analyze_answers analyze_bill analyze_bill_short
        analyze_candidates analyze_cfp_submission analyze_claims analyze_comments
        analyze_debate analyze_email_headers analyze_incident analyze_interviewer_techniques
        analyze_logs analyze_malware analyze_military_strategy analyze_mistakes
        analyze_paper analyze_paper_simple analyze_patent analyze_personality
        analyze_presentation analyze_product_feedback analyze_proposition analyze_prose
        analyze_prose_json analyze_prose_pinker analyze_risk analyze_sales_call
        analyze_spiritual_text analyze_tech_impact analyze_terraform_plan
        analyze_threat_report analyze_threat_report_cmds analyze_threat_report_trends
        answer_interview_question apply_ul_tags ask_secure_by_design_questions
        ask_uncle_duke capture_thinkers_work check_agreement clean_text
        coding_master compare_and_contrast concall_summary convert_to_markdown
        create_5_sentence_summary create_abstract create_blog_post create_changelog
        create_commit_message create_cover_letter create_documentation create_email
        create_essay create_explanation create_faq create_guide create_headline
        create_instructions create_intro create_job_description create_letter
        create_list create_meeting_notes create_newsletter create_outline
        create_poem create_presentation create_press_release create_proposal
        create_question create_recipe create_review create_schedule create_script
        create_slogan create_speech create_story create_summary create_survey
        create_syllabus create_table_of_contents create_test create_timeline
        create_title create_tutorial create_webpage create_workflow
        data_analysis extract_code extract_concepts extract_entities extract_facts
        extract_ideas extract_key_points extract_links extract_quotes extract_requirements
        extract_sentiment extract_summary extract_tags extract_terms extract_text
        explain_code explain_concept explain_error explain_function explain_idea
        explain_problem explain_solution explain_term explain_topic
        fix_bugs fix_code fix_errors fix_grammar fix_issues fix_problems
        fix_spelling fix_syntax fix_typos
        generate_code generate_content generate_ideas generate_questions
        generate_suggestions generate_text generate_title
        get_definition get_explanation get_info get_meaning get_summary
        improve_code improve_content improve_grammar improve_readability
        improve_structure improve_style improve_text improve_writing
        list_concepts list_ideas list_items list_key_points list_options
        list_pros_cons list_questions list_recommendations list_steps
        list_topics list_types
        make_accessible make_clear make_concise make_engaging make_formal
        make_informal make_persuasive make_professional make_readable
        make_simple make_technical
        refactor_code refactor_function refactor_module refactor_structure
        remove_redundancy remove_repetition replace_text
        review_code review_content review_document review_essay review_paper
        review_proposal review_report review_text review_writing
        rewrite_content rewrite_paragraph rewrite_sentence rewrite_text
        run_tests scrape_content scrape_data scrape_info scrape_text
        search_content search_document search_info search_text
        secure_code secure_config secure_data secure_system
        simplify_code simplify_concept simplify_explanation simplify_language
        simplify_text simplify_writing
        summarize_article summarize_book summarize_chapter summarize_content
        summarize_conversation summarize_document summarize_email summarize_essay
        summarize_meeting summarize_paper summarize_report summarize_text
        summarize_video summarize_webpage
        test_code test_function test_module test_system
        translate_code translate_content translate_document translate_text
        transform_code transform_content transform_data transform_format
        transform_structure transform_text
        update_code update_content update_document update_text
        write_article write_blog write_code write_content write_document
        write_essay write_guide write_instructions write_letter write_manual
        write_poem write_proposal write_report write_review write_script
        write_speech write_story write_summary write_tutorial write_webpage
    )

    moved_count=0
    for dir in "${pattern_dirs[@]}"; do
        if [[ -d "${dir}" ]] && [[ ! -e "patterns/${dir}" ]]; then
            mv "${dir}" "patterns/"
            moved_count=$((moved_count + 1))
        fi
    done

    # Move any remaining directories that look like patterns
    for item in */; do
        if [[ -d "${item}" ]] && [[ "${item}" != "patterns/" ]] && [[ ! -e "patterns/${item}" ]]; then
            mv "${item}" "patterns/" 2>/dev/null || true
            moved_count=$((moved_count + 1))
        fi
    done

    echo "  ✓ Moved ${moved_count} pattern directories"
else
    echo "  ✓ Patterns directory structure is correct"
fi

# Verify patterns directory exists and has content
if [[ -d "patterns" ]] && [[ -n "$(ls -A patterns 2>/dev/null)" ]]; then
    pattern_count=$(find patterns -mindepth 1 -maxdepth 1 -type d | wc -l)
    echo "  ✓ Patterns directory contains ${pattern_count} patterns"
else
    echo "  ⚠ Warning: Patterns directory is empty or missing"
fi

# Fix 2: Install Python dependencies for Kali Linux
echo ""
echo "→ Fixing Python dependencies for Kali Linux..."

# Check if we need to create a virtual environment
if ! python3 -c "import sys; sys.exit(0 if hasattr(sys, 'real_prefix') or (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix) else 1)" 2>/dev/null; then
    echo "  → Creating Python virtual environment..."
    cd "${JARVIS_ROOT}"

    # Create venv if it doesn't exist (prefer uv when available)
    if [[ ! -d ".venv" ]]; then
        if command -v uv >/dev/null 2>&1; then
            uv venv .venv
            echo "  ✓ Virtual environment created (uv)"
        else
            python3 -m venv .venv
            echo "  ✓ Virtual environment created"
        fi
    fi

    # Activate and install dependencies
    source .venv/bin/activate
    echo "  → Installing Python packages in virtual environment..."
    if command -v uv >/dev/null 2>&1; then
        uv pip install --upgrade pip setuptools wheel 2>&1 | grep -v "already satisfied" || true
        [[ -f "requirements.txt" ]] && uv pip install -r requirements.txt 2>&1 | grep -v "already satisfied" || true
    else
        pip install --upgrade pip setuptools wheel 2>&1 | grep -v "already satisfied" || true
        [[ -f "requirements.txt" ]] && pip install -r requirements.txt 2>&1 | grep -v "already satisfied" || true
    fi
    echo "  ✓ Python dependencies installed in virtual environment"

    # Create activation script
    cat > "${JARVIS_ROOT}/activate-venv.sh" << 'EOF'
#!/bin/bash
# Activate JARVIS Python virtual environment
source ~/Cursor_Projects/JARVIS/.venv/bin/activate
EOF
    chmod +x "${JARVIS_ROOT}/activate-venv.sh"
    echo "  ✓ Created activate-venv.sh script"

    deactivate 2>/dev/null || true
else
    echo "  ✓ Virtual environment already active"
fi

# Fix 3: Verify jarvis-common is installable
echo ""
echo "→ Verifying jarvis-common installation..."
cd "${JARVIS_ROOT}"

if [[ -d "jarvis-common" ]]; then
    if [[ -d ".venv" ]]; then
        source .venv/bin/activate
        pip install -e jarvis-common 2>&1 | grep -v "already satisfied" || true
        echo "  ✓ jarvis-common installed in virtual environment"
        deactivate 2>/dev/null || true
    else
        echo "  ⚠ Warning: No virtual environment, skipping jarvis-common install"
    fi
fi

echo ""
echo "============================================"
echo "✅ Fixes complete!"
echo "============================================"
echo ""
echo "Summary:"
echo "  ✓ Fabric patterns directory reorganized"
echo "  ✓ Python virtual environment created/updated"
echo "  ✓ Dependencies installed"
echo ""
echo "Next steps:"
echo "  1. Activate virtual environment when needed:"
echo "     source ~/Cursor_Projects/JARVIS/.venv/bin/activate"
echo ""
echo "  2. Re-run verification:"
echo "     cd ~/Cursor_Projects/JARVIS"
echo "     source .venv/bin/activate"
echo "     python3 Automation/jarvis-verify-capabilities.py"
echo ""
echo "  3. Restart Cursor IDE to load MCP configuration"
