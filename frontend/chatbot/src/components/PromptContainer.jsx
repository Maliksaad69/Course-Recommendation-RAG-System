import React from 'react'

const PromptContainer = () => {
  return (
    <div className='prompt-container'>
        <div className='prompt-wrapper'>
            <form action="#" className="prompt-form">
                <input type="text" placeholder="Ask Gemini" className="prompt-input"></input>
                <div className='prompt-actions'>
                    <button id="add-file-btn" className='material-symbols-rounded'>
                        attach_file
                    </button>
                    <button id="theme-toggle-btn" className='material-symbols-rounded'>
                        attach_file
                    </button>
                  
                </div>
            </form>

        <button id="delete-chat-btn" className='material-symbols-rounded'>delete</button>
        <button id="theme-togle-btn" className='material-symbols-rounded'>light_mode</button>
        <p className='disclaimer-text'> Gemini can make mistakes , to double check the responses</p>
      
        </div>

        
    </div>
  )
}

export default PromptContainer
