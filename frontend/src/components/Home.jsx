import React from "react";
import ProjectCreator from "./ProjectCreator";

export default function Home({ user }) {
  const name = user?.name || "Guest";
  return (
    <div className="max-w-4xl mx-auto">
      <div className="text-center py-20">
        <h1 className="text-4xl font-bold">Welcome, {name}.</h1>
        <p className="mt-4 text-lg">Let's create some art!</p>
        <div className="mt-6">
          <ProjectCreator />
        </div>
      </div>
    </div>
  );
}

