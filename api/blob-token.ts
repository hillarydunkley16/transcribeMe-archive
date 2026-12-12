// Hands the browser a short-lived token to upload straight to Blob. Flask stays the only thing that
// creates letters; this function only decides who may upload, using Flask's own signed session cookie.
import { handleUpload, type HandleUploadBody } from "@vercel/blob/client";
import { authorizeUpload, UploadDenied } from "./_lib/authorize.js";

export async function POST(request: Request): Promise<Response> {
  const secret = process.env.SECRET_KEY ?? "";
  const cookieHeader = request.headers.get("cookie") ?? undefined;
  try {
    const body = (await request.json()) as HandleUploadBody;
    const result = await handleUpload({
      request,
      body,
      onBeforeGenerateToken: async (pathname) => authorizeUpload({ cookieHeader, secret, pathname }),
    });
    return Response.json(result, { headers: { "Cache-Control": "no-store" } });
  } catch (error) {
    if (error instanceof UploadDenied) return Response.json({ error: "Not allowed" }, { status: 403 });
    console.error("blob-token failed", error);
    return Response.json({ error: "Could not start the upload" }, { status: 400 });
  }
}
