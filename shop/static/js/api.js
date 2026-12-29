/** The shop refused a request. The message is the shop's own. */
export class ApiError extends Error {
  /** Keeps the HTTP status beside the message. */
  constructor(status, message) {
    super(message);
    this.status = status;
  }
}

/** The error as a sentence for the shopper. */
export function describe(error) {
  if (error instanceof ApiError) return `The server answered ${error.status}: ${error.message}`;
  return "The shop could not be reached. Check that it is running.";
}

/** The message inside an error answer, or the answer itself when it is plain text. */
function messageIn(text) {
  try {
    return JSON.parse(text).error || text;
  } catch {
    return text;
  }
}

/** Talks to the shop's server for the signed-in user. */
export class Api {
  /** Reads the sign-in token from this memory before every request. */
  constructor(memory) {
    this.memory = memory;
  }

  /** Sends one request and returns the answer. Throws an ApiError when the shop refuses. */
  async send(method, path, body) {
    const headers = { "content-type": "application/json" };
    if (this.memory.token) headers.authorization = `Bearer ${this.memory.token}`;
    const response = await fetch(path, { method, headers, body: body && JSON.stringify(body) });
    const text = await response.text();
    if (!response.ok) throw new ApiError(response.status, messageIn(text) || response.statusText);
    return JSON.parse(text);
  }

  /** Asks for something without changing it. */
  get(path) {
    return this.send("GET", path);
  }

  /** Sends something new. */
  post(path, body) {
    return this.send("POST", path, body);
  }
}
