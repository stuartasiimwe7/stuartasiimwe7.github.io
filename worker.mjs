const recipient = "stuartasiimwe7@gmail.com";
const sender = "dev@stuartasiimwe.com";
const maxBytes = 24_000;

function message(text, status) {
  return new Response(text, {
    status,
    headers: { "Cache-Control": "no-store", "Content-Type": "text/plain; charset=utf-8" },
  });
}

async function readFields(request) {
  const reader = request.body?.getReader();
  if (!reader) return null;
  const decoder = new TextDecoder();
  let body = "";
  let bytes = 0;
  while (true) {
    const { done, value } = await reader.read();
    if (done) break;
    bytes += value.byteLength;
    if (bytes > maxBytes) {
      await reader.cancel();
      return null;
    }
    body += decoder.decode(value, { stream: true });
  }
  return new URLSearchParams(body + decoder.decode());
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.pathname === "/api/contact") {
      if (request.method !== "POST") return new Response(null, { status: 405, headers: { Allow: "POST" } });
      if (request.headers.get("Origin") !== url.origin || url.hostname !== env.CONTACT_HOST) {
        return message("Submit from the contact page.", 403);
      }
      if (request.headers.get("Content-Type")?.split(";")[0] !== "application/x-www-form-urlencoded") {
        return message("Unsupported form format.", 415);
      }
      try {
        const fields = await readFields(request);
        if (!fields) return message("The message is too large.", 413);
        const name = fields.get("name")?.trim();
        const email = fields.get("email")?.trim();
        const subject = fields.get("subject")?.trim();
        const body = fields.get("message")?.trim();
        const token = fields.get("cf-turnstile-response");
        if (!name || name.length > 100 || !email || email.length > 254 ||
            !/^[^\s@<>]+@[^\s@<>]+\.[^\s@<>]+$/.test(email) ||
            !subject || subject.length > 160 || /[\r\n]/.test(subject) ||
            !body || body.length > 4000 || !token || token.length > 2048) {
          return message("Check the form fields and complete the verification.", 400);
        }
        const verification = await fetch("https://challenges.cloudflare.com/turnstile/v0/siteverify", {
          method: "POST",
          body: new URLSearchParams({ secret: env.TURNSTILE_SECRET, response: token }),
          signal: AbortSignal.timeout(8000),
        });
        if (!verification.ok) return message("Verification is unavailable. Please try again.", 503);
        const result = await verification.json();
        if (result.success !== true || result.hostname !== env.CONTACT_HOST || result.action !== "contact") {
          return message("Verification failed. Return to the contact form and try again.", 403);
        }
        await env.CONTACT_EMAIL.send({
          from: sender,
          to: recipient,
          replyTo: email,
          subject: "Portfolio contact: " + subject,
          text: `Name: ${name}\nEmail: ${email}\n\n${body}`,
        });
        return Response.redirect(new URL("/thank-you.html", url), 303);
      } catch (error) {
        console.error("Contact submission failed", error?.name);
        return message("Message delivery failed. Please try again or use the email link on the contact page.", 503);
      }
    }
    if (url.pathname.startsWith("/api/")) return message("Not found.", 404);
    return env.ASSETS.fetch(request);
  },
};
