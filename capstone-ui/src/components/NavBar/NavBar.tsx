import React, { useRef } from "react";
import AppBar from "@mui/material/AppBar";
import Toolbar from "@mui/material/Toolbar";
import IconButton from "@mui/material/IconButton";
import MenuIcon from "@mui/icons-material/Menu";
import Typography from "@mui/material/Typography";
import Switch from "@mui/material/Switch";
import Button from "@mui/material/Button";
import Box from "@mui/material/Box";
import { useNavigate } from "react-router-dom";
import { toast } from "react-toastify";

interface NavBarProps {
  onMenuClick: () => void;
  darkMode: boolean;
  onToggleTheme: () => void;
}

const NavBar: React.FC<NavBarProps> = ({
  onMenuClick,
  darkMode,
  onToggleTheme,
}) => {
  const hiddenFileInputRef = useRef<HTMLInputElement>(null);
  const navigate = useNavigate();
  const API_BASE_URL = import.meta.env.VITE_API_URL;

  const handleSelectDirectory = () => {
    if (hiddenFileInputRef.current) {
      hiddenFileInputRef.current.click();
    }
  };

  const handleDirectoryChange = async (
    event: React.ChangeEvent<HTMLInputElement>,
  ) => {
    const files = event.target.files;
    if (files && files.length > 0) {
      const firstFile = files[0];
      const formData = new FormData();
      formData.append("file", firstFile);

      try {
        const response = await fetch(`${API_BASE_URL}/processing/process`, {
          method: "POST",
          body: formData,
        });

        if (response.ok) {
          toast.success("Data set cargado exitosamente");
        } else {
          const errorText = await response.text();
          toast.error("Ocurrió un error al cargar el data set:\n" + errorText);
        }
      } catch (error) {
        console.error("Error:", error);
        toast.error("Error al conectar con el servidor");
      }
    }
  };

  return (
    <AppBar
      position="fixed"
      sx={{ zIndex: (theme) => theme.zIndex.drawer + 1 }}
    >
      <Toolbar>
        {/* Sección izquierda */}
        <Box sx={{ display: "flex", alignItems: "center" }}>
          <IconButton
            color="inherit"
            aria-label="open drawer"
            edge="start"
            onClick={onMenuClick}
            sx={{ mr: 2, display: { md: "none" } }}
          >
            <MenuIcon />
          </IconButton>
          <Button color="inherit" onClick={() => navigate("/login")}>
            Login
          </Button>
          <Button color="inherit" onClick={() => navigate("/chat/dashboard")}>
            Dashboard
          </Button>
        </Box>

        {/* Título centrado */}
        <Box sx={{ flexGrow: 1, display: "flex", justifyContent: "center" }}>
          <Typography variant="h6" component="div">
            Finnisimo Chat
          </Typography>
        </Box>

        {/* Sección derecha */}
        <Box sx={{ display: "flex", alignItems: "center", gap: 2 }}>
          <Switch checked={darkMode} onChange={onToggleTheme} />

          <Button color="inherit" onClick={handleSelectDirectory}>
            Cargar Data Set
          </Button>

          <input
            type="file"
            accept=".csv,.pdf,.txt"
            style={{ display: "none" }}
            ref={hiddenFileInputRef}
            onChange={handleDirectoryChange}
          />
        </Box>
      </Toolbar>
    </AppBar>
  );
};

export default NavBar;
