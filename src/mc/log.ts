import { LocationInUnloadedChunkError, LocationOutOfWorldBoundariesError } from "@minecraft/server";
import { LOG_PREFIX } from "./constants.ts";

const errorCounts = new Map<string, number>();

export function log(message: string): void {
  console.log(`${LOG_PREFIX} ${message}`);
}

/** Registra un error sin inundar el registro si se repite cada tick. */
export function logError(where: string, error: unknown): void {
  const n = (errorCounts.get(where) ?? 0) + 1;
  errorCounts.set(where, n);
  if (n > 3 && n % 200 !== 0) return;
  const text = error instanceof Error ? `${error.message}\n${error.stack ?? ""}` : String(error);
  console.warn(`${LOG_PREFIX} error en ${where} (#${n}): ${text}`);
}

/** Errores normales de algo que se fue a una zona sin cargar (no son fallas del add-on). */
export function isUnloadedError(error: unknown): boolean {
  return error instanceof LocationInUnloadedChunkError || error instanceof LocationOutOfWorldBoundariesError;
}

/** Envuelve una función para que un error nunca detenga el sistema. */
export function guard<A extends unknown[]>(where: string, fn: (...args: A) => void): (...args: A) => void {
  return (...args: A) => {
    try {
      fn(...args);
    } catch (e) {
      logError(where, e);
    }
  };
}
