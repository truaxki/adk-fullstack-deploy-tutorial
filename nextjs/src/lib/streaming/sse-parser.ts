/**
 * SSE Parser Utilities
 *
 * This module handles the extraction and parsing of Server-Sent Event (SSE) data.
 * It contains complex JSON parsing logic for various types of SSE messages
 * including text content, thoughts, function calls, and function responses.
 */

import { ParsedSSEData, RawSSEData } from "./types";

/**
 * Extracts and processes data from SSE JSON strings
 *
 * This function handles the complex parsing of SSE data received from the backend,
 * extracting various types of content including regular text, AI thoughts,
 * function calls/responses, and source information.
 *
 * @param data - Raw SSE data string to parse
 * @returns Structured data object with extracted information
 */
export function extractDataFromSSE(data: string): ParsedSSEData {
  try {
    const parsed: RawSSEData = JSON.parse(data);

    console.log("📄 [SSE PARSER] Raw parsed JSON:", {
      hasContent: !!parsed.content,
      contentType: typeof parsed.content,
      hasParts: !!(parsed.content && typeof parsed.content === 'object' && parsed.content.parts),
      partsLength: parsed.content?.parts?.length || 0,
      author: parsed.author,
      id: parsed.id,
      rawData: JSON.stringify(parsed, null, 2),
    });

    let textParts: string[] = [];
    let agent = "";
    let functionCall = undefined;
    let functionResponse = undefined;

    // Extract message ID from backend
    const messageId = parsed.id;

    // Extract text from content (separate thoughts from regular text)
    const thoughtParts: string[] = [];
    
    // Helper function to extract parts from content (handles both string and object format)
    const extractPartsFromContent = (content: unknown): unknown[] | null => {
      // Handle case where content is a JSON string (MATCH MESSAGE CONVERTER)
      if (typeof content === "string") {
        try {
          const parsedContent = JSON.parse(content) as { parts?: unknown[] };
          return parsedContent.parts && Array.isArray(parsedContent.parts) ? parsedContent.parts : null;
        } catch (error) {
          console.warn("⚠️ [SSE PARSER] Failed to parse JSON content string:", error);
          return null;
        }
      }
      
      // Handle case where content is already an object with parts
      if (content && typeof content === "object" && "parts" in content) {
        const contentWithParts = content as { parts?: unknown[] };
        if (contentWithParts.parts && Array.isArray(contentWithParts.parts)) {
          return contentWithParts.parts;
        }
      }
      
      return null;
    };
    
    // Handle Agent Engine format (actions.state_delta.research_plan)
    if (parsed.actions && parsed.actions.state_delta && parsed.actions.state_delta.research_plan) {
      const researchPlan = parsed.actions.state_delta.research_plan;
      
      console.log("🔍 [SSE PARSER] Found Agent Engine thoughts in state_delta:", {
        hasResearchPlan: !!researchPlan,
        researchPlanPreview: researchPlan.substring(0, 100) + "..."
      });
      
      // Split the research_plan into thoughts (planning/analysis) and final response
      // The final response typically comes after the detailed planning
      const sections = researchPlan.split(/\n\n(?=[A-Z])/); // Split on double newline followed by capital letter (new section)
      
      // Look for the final response section (usually starts without markdown headers)
      let finalResponse = "";
      let thoughtContent = "";
      
      for (let i = sections.length - 1; i >= 0; i--) {
        const section = sections[i].trim();
        // If section doesn't start with ** (markdown header) and is substantial, it's likely the final response
        if (!section.startsWith("**") && !section.startsWith("##") && !section.startsWith("###") && section.length > 50) {
          finalResponse = section;
          // Everything before this is thought content
          thoughtContent = sections.slice(0, i).join("\n\n");
          break;
        }
      }
      
      // If we couldn't separate cleanly, treat the whole thing as thoughts for now
      if (!finalResponse) {
        thoughtContent = researchPlan;
      } else {
        // Add the final response as text content
        textParts.push(finalResponse);
      }
      
      // Add the thought content to thoughts (if any)
      if (thoughtContent.trim()) {
        thoughtParts.push(thoughtContent);
      }
      
      console.log("🔍 [SSE PARSER] Agent Engine content separation:", {
        hasThoughts: !!thoughtContent,
        hasFinalResponse: !!finalResponse,
        thoughtPreview: thoughtContent ? thoughtContent.substring(0, 100) + "..." : "none",
        responsePreview: finalResponse ? finalResponse.substring(0, 100) + "..." : "none"
      });
    }
    
    // Handle content.parts format using helper (MATCH MESSAGE CONVERTER LOGIC)
    const contentParts = extractPartsFromContent(parsed.content);
    if (contentParts && contentParts.length > 0) {
      console.log("🔍 [SSE PARSER] Processing content parts:", {
        partsCount: contentParts.length,
        contentType: typeof parsed.content,
        parts: contentParts.map(
          (part: unknown, index: number) => {
            const typedPart = part as { text?: string; thought?: boolean };
            return {
              index,
              hasText: !!typedPart.text,
              hasThought: !!typedPart.thought,
              thoughtValue: typedPart.thought,
              textPreview: typedPart.text
                ? typedPart.text.substring(0, 100) + "..."
                : "no text",
            };
          }
        ),
      });

      // MATCH MESSAGE CONVERTER: Extract NON-THOUGHT text for regular content
      textParts = contentParts
        .filter((part: unknown) => {
          const typedPart = part as { text?: string; thought?: boolean };
          return typedPart.text && !typedPart.thought;  // Only non-thought parts
        })
        .map((part: unknown) => {
          const typedPart = part as { text?: string };
          return typedPart.text!;
        })
        .filter((text): text is string => text !== undefined && text.trim().length > 0);

      // MATCH MESSAGE CONVERTER: Extract THOUGHT text separately  
      const extractedThoughts = contentParts
        .filter((part: unknown) => {
          const typedPart = part as { text?: string; thought?: boolean };
          return typedPart.text && typedPart.thought === true;  // Only thought parts with explicit true
        })
        .map((part: unknown) => {
          const typedPart = part as { text?: string };
          return typedPart.text!;
        })
        .filter((text): text is string => text !== undefined && text.trim().length > 0);
        
      // Add extracted thoughts to thoughtParts array
      thoughtParts.push(...extractedThoughts);
      
      console.log("🧠 [SSE PARSER] Thought extraction from content parts:", {
        contentType: typeof parsed.content,
        totalParts: contentParts.length,
        thoughtParts: extractedThoughts.length,
        textParts: textParts.length,
        extractedThoughts: extractedThoughts,
        thoughtsPreview: extractedThoughts.map(t => t.substring(0, 100) + "...")
      });

      // Check for function calls
      const functionCallPart = contentParts.find((part: unknown) => {
        const typedPart = part as { functionCall?: unknown };
        return typedPart.functionCall;
      });
      if (functionCallPart) {
        const typedPart = functionCallPart as { functionCall?: unknown };
        functionCall = typedPart.functionCall as {
          name: string;
          args: Record<string, unknown>;
          id: string;
        };
      }

      // Check for function responses
      const functionResponsePart = contentParts.find((part: unknown) => {
        const typedPart = part as { functionResponse?: unknown };
        return typedPart.functionResponse;
      });
      if (functionResponsePart) {
        const typedPart = functionResponsePart as { functionResponse?: unknown };
        functionResponse = typedPart.functionResponse as {
          name: string;
          response: Record<string, unknown>;
          id: string;
        };
      }
    }

    console.log("🧠 [SSE PARSER] Final thought extraction results:", {
      thoughtPartsCount: thoughtParts.length,
      textPartsCount: textParts.length,
      thoughtPreviews: thoughtParts.map((t) => t.substring(0, 50) + "..."),
      textPreviews: textParts.map((t) => t.substring(0, 50) + "..."),
      fullThoughts: thoughtParts, // 🔍 FULL THOUGHTS DEBUG
      // 🚀 PRODUCTION DEBUGGING
      environment: process.env.NODE_ENV || 'development',
      timestamp: new Date().toISOString(),
      messageId: messageId,
      hasAgentEngine: !!(parsed.actions && parsed.actions.state_delta),
      hasContentParts: !!(parsed.content && (
        (typeof parsed.content === 'object' && parsed.content.parts) ||
        (typeof parsed.content === 'string')
      ))
    });
    
    // 🔍 EXPLICIT THOUGHT DEBUG
    if (thoughtParts.length > 0) {
      console.log("✅ [SSE PARSER] THOUGHTS FOUND! Count:", thoughtParts.length);
      thoughtParts.forEach((thought, i) => {
        console.log(`🧠 [SSE PARSER] Thought ${i+1}:`, thought);
      });
    } else {
      console.log("❌ [SSE PARSER] NO THOUGHTS EXTRACTED");
    }

    // Extract agent information
    if (parsed.author) {
      agent = parsed.author;
    }

    return {
      messageId,
      textParts,
      thoughtParts,
      agent,
      functionCall,
      functionResponse,
    };
  } catch (error) {
    return handleSSEParsingError(data, error);
  }
}

/**
 * Handles errors that occur during SSE data parsing
 *
 * @param data - Original data that failed to parse
 * @param error - The parsing error
 * @returns Default parsed data structure with error information logged
 */
function handleSSEParsingError(data: string, error: unknown): ParsedSSEData {
  const truncatedData =
    data.length > 200 ? data.substring(0, 200) + "..." : data;
  console.error(
    'Error parsing SSE data. Raw data (truncated): "',
    truncatedData,
    '". Error details:',
    error
  );

  return {
    messageId: undefined,
    textParts: [],
    thoughtParts: [],
    agent: "",
    functionCall: undefined,
    functionResponse: undefined,
  };
}

/**
 * Validates if a parsed SSE data object is valid
 *
 * @param data - Parsed SSE data to validate
 * @returns True if the data structure is valid, false otherwise
 */
export function validateParsedSSEData(data: ParsedSSEData): boolean {
  return (
    Array.isArray(data.textParts) &&
    Array.isArray(data.thoughtParts) &&
    typeof data.agent === "string"
  );
}

/**
 * Checks if parsed SSE data contains meaningful content
 *
 * @param data - Parsed SSE data to check
 * @returns True if the data contains any meaningful content
 */
export function hasSSEContent(data: ParsedSSEData): boolean {
  return (
    data.textParts.length > 0 ||
    data.thoughtParts.length > 0 ||
    data.functionCall !== undefined ||
    data.functionResponse !== undefined ||
    data.agent !== ""
  );
}
