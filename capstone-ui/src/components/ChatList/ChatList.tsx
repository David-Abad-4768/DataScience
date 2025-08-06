import React, { useEffect, useState } from "react";
import {
  Box,
  List,
  ListItemButton,
  ListItemText,
  Typography,
  IconButton,
  Button,
  Dialog,
  DialogTitle,
  DialogContent,
  TextField,
  DialogActions,
} from "@mui/material";
import DeleteIcon from "@mui/icons-material/Delete";
import AddIcon from "@mui/icons-material/Add";
import { useNavigate, useParams } from "react-router-dom";
import { toast } from "react-toastify";

// NOTE: Place <ToastContainer /> once in App.tsx, not here.

interface Chat {
  chat_id: string;
  title: string;
}

const ChatList: React.FC = () => {
  const [chats, setChats] = useState<Chat[]>([]);
  const [open, setOpen] = useState(false);
  const [newTitle, setNewTitle] = useState("");
  const navigate = useNavigate();
  const { chatId } = useParams();
  const API_BASE_URL = import.meta.env.VITE_API_URL;

  useEffect(() => {
    const fetchChats = async () => {
      try {
        const token = localStorage.getItem("access_token");
        const response = await fetch(`${API_BASE_URL}/chat`, {
          headers: { Authorization: `Bearer ${token}` },
        });
        if (!response.ok) throw new Error("Failed to fetch chats");
        const data: Chat[] = await response.json();
        setChats(data);
      } catch (err) {
        console.error("Error loading chats:", err);
        toast.error("Could not load chats");
      }
    };
    fetchChats();
  }, [API_BASE_URL]);

  const handleDelete = async (chat_id: string) => {
    try {
      const token = localStorage.getItem("access_token");
      const response = await fetch(`${API_BASE_URL}/chat/${chat_id}`, {
        method: "DELETE",
        headers: { Authorization: `Bearer ${token}` },
      });
      if (!response.ok) throw new Error("Failed to delete chat");
      setChats((prev) => prev.filter((c) => c.chat_id !== chat_id));
      toast.success("Chat deleted successfully");
    } catch (err) {
      console.error("Error deleting chat:", err);
      toast.error("Failed to delete chat");
    }
  };

  const handleCreate = async () => {
    try {
      const token = localStorage.getItem("access_token");
      const response = await fetch(`${API_BASE_URL}/chat`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({ title: newTitle }),
      });
      if (!response.ok) throw new Error("Failed to create chat");
      const created: Chat = await response.json();
      setChats((prev) => [created, ...prev]);
      setOpen(false);
      setNewTitle("");
      toast.success("Chat created successfully");
    } catch (err) {
      console.error("Error creating chat:", err);
      toast.error("Failed to create chat");
    }
  };

  return (
    <>
      <Box sx={{ display: "flex", justifyContent: "center", my: 2 }}>
        <Button
          variant="contained"
          startIcon={<AddIcon />}
          onClick={() => setOpen(true)}
        >
          New Chat
        </Button>
      </Box>

      {chats.length === 0 ? (
        <Typography p={2}>Loading chats...</Typography>
      ) : (
        <List>
          {chats.map((chat) => (
            <ListItemButton
              key={chat.chat_id}
              selected={chat.chat_id === chatId}
              onClick={() => navigate(`/chat/${chat.chat_id}`)}
              sx={{ display: "flex", alignItems: "center" }}
            >
              <ListItemText primary={chat.title} />
              <IconButton
                edge="end"
                aria-label="delete"
                onClick={(e) => {
                  e.stopPropagation();
                  handleDelete(chat.chat_id);
                }}
                sx={{ ml: 2 }}
              >
                <DeleteIcon />
              </IconButton>
            </ListItemButton>
          ))}
        </List>
      )}

      <Dialog open={open} onClose={() => setOpen(false)}>
        <DialogTitle>Create New Chat</DialogTitle>
        <DialogContent>
          <TextField
            autoFocus
            margin="dense"
            label="Title"
            fullWidth
            value={newTitle}
            onChange={(e) => setNewTitle(e.target.value)}
          />
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setOpen(false)}>Cancel</Button>
          <Button onClick={handleCreate} disabled={!newTitle.trim()}>
            Create
          </Button>
        </DialogActions>
      </Dialog>
    </>
  );
};

export default ChatList;
