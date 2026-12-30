type Config = {
  apiUrl?: string
  clerkPublishableKey?: string
  clerkJwtTemplate?: string
  tenantId?: string
}

/** Set by /config.js before the page starts. */
export const config: Config = (globalThis as { necsoraConfig?: Config }).necsoraConfig ?? {}
