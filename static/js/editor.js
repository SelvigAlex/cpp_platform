// Lightweight local editor using a textarea overlay and Prism for highlighting
(function(window){
  function initLocalEditor(selector){
    try{
      console.debug('initLocalEditor called with selector:', selector);
      const textarea = document.querySelector(selector);
      if(!textarea) {
        console.debug('initLocalEditor: textarea not found for', selector);
        return;
      }

      const initial = textarea.value || `#include <iostream>\nusing namespace std;\n\nint main() {\n    // Напишите ваше решение здесь\n\n    return 0;\n}`;
      if(!textarea.value) textarea.value = initial;

      // Remember original parent so we insert wrapper correctly
      const originalParent = textarea.parentNode;

      // Build DOM
      const wrapper = document.createElement('div');
      wrapper.className = 'editor-wrapper';

      const gutter = document.createElement('div');
      gutter.className = 'editor-gutter';
      const gutterPre = document.createElement('pre');
      gutterPre.className = 'line-numbers';
      gutterPre.textContent = '';
      gutter.appendChild(gutterPre);

      const content = document.createElement('div');
      content.className = 'editor-content';
      // highlighted pre
      const highlightPre = document.createElement('pre');
      highlightPre.className = 'language-cpp code-block';
      const highlightCode = document.createElement('code');
      highlightCode.className = 'language-cpp';
      highlightPre.appendChild(highlightCode);
      content.appendChild(highlightPre);

      // Style textarea for overlay
      textarea.classList.add('editor-textarea');

      // Insert wrapper into DOM before the textarea, then move textarea inside wrapper
      if (originalParent) {
        originalParent.insertBefore(wrapper, textarea);
      }
      wrapper.appendChild(gutter);
      wrapper.appendChild(content);
      wrapper.appendChild(textarea);

      // Sync helpers
      function updateLineNumbers(){
        const lines = textarea.value.split('\n').length || 1;
        let out='';
        for(let i=1;i<=lines;i++) out += i + '\n';
        gutterPre.textContent = out;
      }

      function updateHighlight(){
        // copy text to code element preserving whitespace
        highlightCode.textContent = textarea.value || '';
        if(window.Prism && typeof Prism.highlightElement === 'function'){
          Prism.highlightElement(highlightCode);
        }
      }

      // Initial
      updateLineNumbers();
      updateHighlight();

      // Events
      textarea.addEventListener('input', function(){
        updateLineNumbers();
        updateHighlight();
      });
      textarea.addEventListener('scroll', function(){
        highlightPre.scrollTop = textarea.scrollTop;
        gutterPre.scrollTop = textarea.scrollTop;
      });

      // Tab handling
      textarea.addEventListener('keydown', function(e){
        if(e.key === 'Tab'){
          e.preventDefault();
          const start = this.selectionStart;
          const end = this.selectionEnd;
          // insert tab
          const value = this.value;
          this.value = value.substring(0,start) + '\t' + value.substring(end);
          // move cursor
          this.selectionStart = this.selectionEnd = start + 1;
          updateLineNumbers();
          updateHighlight();
        }
        // Ctrl/Cmd + / for comment toggle (basic)
        if((e.ctrlKey || e.metaKey) && e.key === '/'){
          e.preventDefault();
          const start = this.selectionStart; const end = this.selectionEnd;
          const selected = this.value.substring(start,end);
          // simple toggle: add // at start of each selected line if not all commented
          const lines = selected.split('\n');
          const allCommented = lines.every(l => l.trim().startsWith('//'));
          let replaced;
          if(allCommented){
            replaced = lines.map(l => l.replace(/^\s*\/\/(\s?)/,'')).join('\n');
          } else {
            replaced = lines.map(l => '// ' + l).join('\n');
          }
          this.value = this.value.substring(0,start) + replaced + this.value.substring(end);
          this.selectionStart = start; this.selectionEnd = start + replaced.length;
          updateLineNumbers(); updateHighlight();
        }
      });

      // Ensure form submit uses textarea value (it's the real input)
      const form = textarea.closest('form');
      if(form){
        form.addEventListener('submit', function(){
          // nothing to do, textarea already contains code
        });
      }

      // expose resetCode
      window.resetCode = function(){
        textarea.value = initial;
        updateLineNumbers(); updateHighlight();
        textarea.focus();
      };
    } catch (err) {
      console.error('initLocalEditor error:', err);
    }
  }

  // Export to window
  window.initLocalEditor = initLocalEditor;
})(window);
