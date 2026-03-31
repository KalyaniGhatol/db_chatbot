import React from 'react';

const Message = ({ msg }) => {
  const isUser = msg.role === 'user';
  
  return (
    <div className={`message-wrapper ${isUser ? 'user' : 'bot'}`}>
      <div className="message-bubble">
        {msg.content}
      </div>
      <span className="message-time">
        {new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
      </span>
    </div>
  );
};

export default Message;
