import React from "react";
import ProjectCreator from "./ProjectCreator";

export default function Home({ user }) {
  const name = user?.name || "Guest";
  return (
    <div className="max-w-4xl mx-auto">
      <div className="text-center py-20">
        <h1 className="text-5xl font-light text-gray-800 mb-6">Welcome, {name}</h1>
        <p className="text-lg text-gray-600 font-medium tracking-wide mb-2">Let's create some art</p>
        <div className="w-16 h-0.5 bg-gradient-to-r from-sage via-peach to-rose mx-auto"></div>
        <div className="mt-6">
          <ProjectCreator />
        </div>
      </div>
    </div>
  );
}

