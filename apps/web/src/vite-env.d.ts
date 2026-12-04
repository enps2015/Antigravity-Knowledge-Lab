/// <reference types="vite/client" />

declare module "*.topojson?raw" {
  const value: string;
  export default value;
}
