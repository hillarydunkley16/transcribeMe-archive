// Entry point for the bundled Blob browser client. Build with: npm run build:client
import { upload } from "@vercel/blob/client";

window.blobUpload = upload;
