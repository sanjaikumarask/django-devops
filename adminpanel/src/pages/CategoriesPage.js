import React, { useEffect, useState } from "react";
import {
  fetchCategories,
  createCategory,
  updateCategory,
  deleteCategory,
} from "../api/products";

const CategoriesPage = () => {
  const [list, setList] = useState([]);
  const [name, setName] = useState("");
  const [edit, setEdit] = useState(null);

  useEffect(() => {
    load();
  }, []);

  const load = async () => {
    try {
      const data = await fetchCategories();
      setList(Array.isArray(data) ? data : data?.results || []);
    } catch (e) {
      console.error("Failed to load categories:", e);
    }
  };

  const handleSave = async () => {
    if (!name.trim()) return;
    try {
      if (edit) {
        await updateCategory(edit, { name: name.trim() });
      } else {
        await createCategory({ name: name.trim() });
      }
      setName("");
      setEdit(null);
      load();
    } catch (e) {
      alert(e?.response?.data?.detail || "Failed to save category");
    }
  };

  const handleDelete = async (id) => {
    if (!window.confirm("Delete this category?")) return;
    try {
      await deleteCategory(id);
      load();
    } catch (e) {
      alert(e?.response?.data?.detail || "Failed to delete category");
    }
  };

  return (
    <div className="page">
      <h2>Categories</h2>

      <div className="card" style={{ marginTop: 20 }}>
        <div className="form-group">
          <label>{edit ? "Edit Category" : "New Category"}</label>
          <input value={name} onChange={(e) => setName(e.target.value)} />
        </div>

        <button className="topbar-button" onClick={handleSave}>
          {edit ? "Save" : "Add"}
        </button>
      </div>

      <div className="card" style={{ marginTop: 20 }}>
        <table className="table">
          <thead>
            <tr>
              <th>Name</th>
              <th>Slug</th>
              <th></th>
            </tr>
          </thead>

          <tbody>
            {list.map((c) => (
              <tr key={c.id}>
                <td>{c.name}</td>
                <td>{c.slug}</td>
                <td>
                  <button
                    className="topbar-button"
                    onClick={() => {
                      setEdit(c.id);
                      setName(c.name);
                    }}
                  >
                    Edit
                  </button>

                  <button
                    style={{ marginLeft: 6 }}
                    className="topbar-logout"
                    onClick={() => handleDelete(c.id)}
                  >
                    Delete
                  </button>
                </td>
              </tr>
            ))}
          </tbody>

        </table>
      </div>
    </div>
  );
};

export default CategoriesPage;
