import React, { useState, useEffect, useRef, useCallback } from "react";
import { useParams } from "react-router-dom";
import { Box, Typography, TextField, Button } from "@mui/material";

interface Message {
  message_id: string;
  chat_id: string;
  content: string;
  created_at: string;
  type: "client" | "system";
}

type MessagePair = Message[];

const ChatDetail: React.FC = () => {
  const { chatId } = useParams<{ chatId: string }>();
  const [message, setMessage] = useState("");
  const [messagePairs, setMessagePairs] = useState<MessagePair[]>([]);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const API_BASE_URL = import.meta.env.VITE_API_URL;

  const token = localStorage.getItem("access_token");

  const fetchMessages = useCallback(async () => {
    if (!chatId) return;
    try {
      const response = await fetch(
        `${API_BASE_URL}/message/chat/${chatId}?offset=0&page_size=10`,
        {
          headers: {
            Authorization: `Bearer ${token}`,
          },
        },
      );
      if (!response.ok) throw new Error("Failed to fetch messages");
      const data = await response.json();
      setMessagePairs(data);
    } catch (error) {
      console.error("Error fetching messages:", error);
    }
  }, [chatId, token, API_BASE_URL]);

  // Llamar al montar o cambiar chatId
  useEffect(() => {
    fetchMessages();
  }, [fetchMessages]);

  // Scroll automático
  useEffect(() => {
    if (messagesEndRef.current) {
      messagesEndRef.current.scrollTop = messagesEndRef.current.scrollHeight;
    }
  }, [messagePairs]);

  // Enviar mensaje al backend
  const handleSend = async () => {
    if (!chatId || message.trim() === "") return;
    try {
      const response = await fetch(`${API_BASE_URL}/message/ask`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({
          chat_id: chatId,
          content: message,
        }),
      });

      if (!response.ok) throw new Error("Error sending message");

      setMessage(""); // Limpiar input
      await fetchMessages(); // Recargar mensajes
    } catch (error) {
      console.error("Error sending message:", error);
    }
  };

  return (
    <Box sx={{ position: "relative", height: "100vh", overflow: "hidden" }}>
      {/* Contenedor de mensajes */}
      <Box
        ref={messagesEndRef}
        sx={{
          overflowY: "auto",
          paddingBottom: "100px",
          height: "100%",
          p: 2,
        }}
      >
        {messagePairs
          .slice()
          .reverse()
          .map((pair, index) => {
            const clientMsg = pair.find((msg) => msg.type === "client");
            const systemMsg = pair.find((msg) => msg.type === "system");

            return (
              <Box key={index} sx={{ mb: 6 }}>
                {/* Cliente (derecha) */}
                {clientMsg && (
                  <Box sx={{ display: "flex", justifyContent: "end", mb: 1 }}>
                    <Box
                      sx={{
                        p: 1,
                        backgroundColor: "#1976d2",
                        color: "#fff",
                        borderRadius: 2,
                        maxWidth: "60%",
                        whiteSpace: "pre-wrap",
                      }}
                    >
                      <Typography variant="body2" sx={{ mb: 0.5 }}>
                        {clientMsg.content}
                      </Typography>
                      <Typography variant="caption" color="inherit">
                        {new Date(clientMsg.created_at).toLocaleTimeString()}
                      </Typography>
                    </Box>
                  </Box>
                )}

                {/* Sistema (izquierda) */}
                {systemMsg && (
                  <Box sx={{ display: "flex", justifyContent: "start", mb: 1 }}>
                    <Box
                      sx={{
                        p: 1,
                        backgroundColor: "#444",
                        color: "#fff",
                        borderRadius: 2,
                        maxWidth: "60%",
                        whiteSpace: "pre-wrap",
                      }}
                    >
                      <Typography variant="body2" sx={{ mb: 0.5 }}>
                        {systemMsg.content}
                      </Typography>
                      <Typography variant="caption" color="inherit">
                        {new Date(systemMsg.created_at).toLocaleTimeString()}
                      </Typography>
                    </Box>
                  </Box>
                )}
              </Box>
            );
          })}
      </Box>

      {/* Input fijo abajo */}
      <Box
        sx={{
          position: "fixed",
          bottom: 0,
          left: 0,
          width: "100%",
          p: 2,
          borderTop: "1px solid #444",
          display: "flex",
          justifyContent: "center",
          backgroundColor: (theme) => theme.palette.background.paper,
          zIndex: 9999,
        }}
      >
        <Box
          sx={{
            width: "90%",
            maxWidth: "800px",
            display: "flex",
            gap: 1,
          }}
        >
          <TextField
            fullWidth
            placeholder="Escribe tu mensaje…"
            value={message}
            onChange={(e) => setMessage(e.target.value)}
            size="small"
          />
          <Button
            variant="contained"
            onClick={handleSend}
            size="small"
            sx={{ height: "40px" }}
          >
            Enviar
          </Button>
        </Box>
      </Box>
    </Box>
  );
};

export default ChatDetail;
