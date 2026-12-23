# What is BroadcastChannel API?

`BroadcastChannel` is a native browser JavaScript API that allows multiple browser's contexts to communicate with each other.

**Note** - BroadcastChannel API does not work across different browsers.

For example:

- Multiple tabs of the same website.
- Multiple windows of the same website.
- A page and an iframe, subject to same-origin restrictions.

The important point is that these contexts must have the **same origin** (same protocol, domain and port).

### Implementation - Imagine we have two tabs open.

**Tab 1 — Send a message**

```javascript
const channel = new BroadcastChannel('auth-channel');

channel.postMessage({
  type: 'LOGIN_SUCCESS',
  userId: 'user123'
});
```

**Tab 2 — Receive the message**

```javascript
const channel = new BroadcastChannel('auth-channel');

channel.onmessage = (event) => {
  console.log('Received:', event.data);

  if (event.data.type === 'LOGIN_SUCCESS') {
    console.log('User has logged in');
  }
};
```

Note: The sender does not receive its own message through its `onmessage` listener.

## **4. Other real-world use cases**

| Use case               | Broadcast message   |
| ---------------------- | ------------------- |
| Login synchronization  | `LOGIN_SUCCESS`     |
| Logout synchronization | `LOGOUT`            |
| Cart updates           | `CART_UPDATED`      |
| Profile updates        | `PROFILE_UPDATED`   |
| Session expiry         | `SESSION_EXPIRED`   |
| Refresh notifications  | `SESSION_REFRESHED` |

For security, don't broadcast JWTs, refresh tokens, passwords or sensitive personal data. Broadcast only the minimum event information required.

## **5. BroadcastChannel vs localStorage vs WebSocket**

| Feature                    | BroadcastChannel | localStorage       | WebSocket                          |
| -------------------------- | ---------------- | ------------------ | ---------------------------------- |
| Tab-to-tab communication   | Yes              | Via storage events | Not directly                       |
| Backend required           | No               | No                 | Yes                                |
| Real-time communication    | Yes              | Event-based        | Yes                                |
| Cross-device communication | No               | No                 | Yes                                |
| Same-origin restriction    | Yes              | Yes                | No such browser-origin requirement |

--------

# Web Locks API in JavaScript

It allows multiple tabs or browser contexts of the same origin to coordinate `access to a shared resource`, ensuring that only `one context holds a particular lock at a time`.

### **Simple example**

```javascript
async function login() {
  await navigator.locks.request('login-lock', async () => {
    console.log('Lock acquired');

    // Perform login operation
    await fetch('/bff/login', {
      method: 'POST'
    });

    console.log('Login completed');
  });
}
```

### **How does it work?**

1. Tab 1 requests `login-lock` and acquires it.
2. Tab 2 requests the same lock.
3. Tab 2 waits because Tab 1 already holds the lock.
4. Tab 1 completes login and releases the lock.
5. Tab 2 acquires the lock and executes its callback.

**Important points:**

- Lock is automatically released when the callback completes or its Promise settles.
- Different tabs of the same origin can coordinate using this API.
- It doesn't work across different browsers like Chrome and Firefox.
- It coordinates browser contexts; it does not replace backend Redis locking or idempotency.

**Distinction:**

- `BroadcastChannel` → Communicates messages between tabs.
- `Web Locks API` → Prevents multiple tabs from executing a critical operation simultaneously.