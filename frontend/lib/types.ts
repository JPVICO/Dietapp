export type Profile = {
  id: number;
  name: string;
  age: number;
  sex: string;
  height_cm: number;
  weight_kg: number;
  activity_factor: number;
  goal: string;
  deficit_kcal: number;
  calorie_target: number;
  protein_target_g: number;
  carb_target_g: number;
  fat_target_g: number;
  fiber_target_g: number;
  water_target_ml: number;
};

export type Food = {
  id: number;
  name: string;
  category: string;
  kcal: number;
  protein_g: number;
  carb_g: number;
  fat_g: number;
  fiber_g: number;
  purchase_unit: string;
  notes?: string | null;
};

export type MacroTotals = {
  kcal: number;
  protein_g: number;
  carb_g: number;
  fat_g: number;
  fiber_g: number;
};

export type MealItem = {
  id: number;
  menu_id: number;
  meal_type: MealType;
  position: number;
  food_id: number;
  food_name: string;
  grams: number;
  kcal: number;
  protein_g: number;
  carb_g: number;
  fat_g: number;
  fiber_g: number;
  note?: string | null;
};

export type MealType =
  | "DESAYUNO"
  | "MEDIA_MANANA"
  | "ALMUERZO"
  | "MEDIA_TARDE"
  | "POST_ENTRENO"
  | "CENA";

export const MEAL_LABELS: Record<MealType, string> = {
  DESAYUNO: "Desayuno",
  MEDIA_MANANA: "Media mañana",
  ALMUERZO: "Almuerzo",
  MEDIA_TARDE: "Media tarde",
  POST_ENTRENO: "Post-entreno",
  CENA: "Cena",
};

export const MEAL_ORDER: MealType[] = [
  "DESAYUNO", "MEDIA_MANANA", "ALMUERZO", "MEDIA_TARDE", "POST_ENTRENO", "CENA",
];

export type MenuMealGroup = {
  meal_type: MealType;
  items: MealItem[];
  totals: MacroTotals;
};

export type Menu = {
  id: number;
  code: "A" | "B";
  name: string;
  description?: string | null;
  meals: MenuMealGroup[];
  totals: MacroTotals;
};

export type WeekDay = {
  id: number;
  day_of_week: number;
  label: string;
  menu_id: number;
  menu_code: "A" | "B";
  totals: MacroTotals;
};

export type WeekData = {
  days: WeekDay[];
  weekly_average: MacroTotals;
  target: MacroTotals;
};

export type ShoppingItem = {
  food_id: number;
  name: string;
  category: string;
  total_grams: number;
  rounded_amount: number;
  unit: string;
  used_in_meals: number;
};

export type ShoppingList = {
  items: ShoppingItem[];
  categories: Record<string, ShoppingItem[]>;
  generated_at: string;
};
