// cm6-entry.js
import {EditorState} from "@codemirror/state";
import {EditorView, keymap} from "@codemirror/view";
import {defaultKeymap} from "@codemirror/commands";
import {cpp} from "./dist/index.js"; // ваш собранный lang-cpp (dist/index.js)
import {lineNumbers} from "@codemirror/gutter";
import {indentWithTab} from "@codemirror/commands";

// create and export init function for the page
export function initCM6Editor(textareaSelector) {
  const textarea = document.querySelector(textareaSelector);
  if (!textarea) return;

  // create a container div and replace/hide textarea (we leave textarea for form submit)
  const wrapper = document.createElement('div');
  wrapper.style.position = 'relative';
  wrapper.style.width = '100%';
  wrapper.style.height = '420px';

  // Insert wrapper before textarea and hide textarea visually (but keep in DOM)
  textarea.parentNode.insertBefore(wrapper, textarea);
  textarea.style.display = 'none';

  // initial content
  const startDoc = textarea.value || `#include <iostream>\nusing namespace std;\n\nint main() {\n    // Напишите ваше решение здесь\n\n    return 0;\n}`;

  // create editor state
  const state = EditorState.create({
    doc: startDoc,
    extensions: [
      cpp(), // language support from dist/index.js
      lineNumbers(),
      keymap.of([indentWithTab, ...defaultKeymap]),
      EditorView.lineWrapping
    ]
  });

  const view = new EditorView({
    state,
    parent: wrapper
  });

  // On submit, copy editor content into textarea
  const form = textarea.closest('form');
  if (form) {
    form.addEventListener('submit', () => {
      textarea.value = view.state.doc.toString();
    });
  }

  // expose reset function
  window.resetCode = function() {
    view.dispatch({
      changes: { from: 0, to: view.state.doc.length, insert: startDoc }
    });
    view.focus();
  };
}